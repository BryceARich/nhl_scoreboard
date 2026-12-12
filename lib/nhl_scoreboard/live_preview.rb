# frozen_string_literal: true

require_relative "preview_server"
require_relative "mirrored_matrix"
require_relative "tailscale_address"

module NhlScoreboard
  # Shows what `bin/scoreboard` is drawing on the panels in a browser, from another device on the
  # local network (C1-34, ADR 0076). It starts a {PreviewServer} on its own thread and wraps the
  # matrix in a {MirroredMatrix}. PNGs are encoded on a third thread, at low priority, and only for
  # frames recorded while a viewer is connected, so the render loop never waits on it.
  #
  # The preview has no authentication. It binds 127.0.0.1 unless told otherwise; a LAN address is
  # for a trusted home network only, and the port must never be forwarded through the router.
  #
  # The host {TAILSCALE} binds this machine's tailnet address only, and answers only clients with a
  # tailnet address (C1-36, ADR 0078). Until Tailscale has an address, it retries on its own thread;
  # it never binds any other address in its place.
  #
  # A port in use, a browser that drops, or a frame that fails to encode is logged once and never
  # stops the boards.
  #
  # @example
  #   matrix = NhlScoreboard::LivePreview.start(matrix, shadow_font: bdf, port: 8080) # a matrix to draw on
  class LivePreview
    # @return [String] the default address: this machine only.
    DEFAULT_BIND = "127.0.0.1"

    # @return [String] the host that means "this machine's Tailscale address".
    TAILSCALE = "tailscale"

    # @return [Integer] seconds between tries while Tailscale has no address to bind.
    RETRY_SECONDS = 10

    # @return [Integer] default frames a second.
    DEFAULT_FPS = 4

    # @return [Integer] pixels per LED in the PNG; small, since the Pi pays to encode it.
    DEFAULT_SCALE = 4

    # Opens the preview and returns the matrix to draw on. If the port can't be opened, it logs that
    # and returns +matrix+ unchanged, so the boards run without a preview. With the {TAILSCALE} host
    # it returns at once and opens the port when Tailscale has an address.
    #
    # @param matrix [Matrix, FakeMatrix] the matrix the display would draw on.
    # @param shadow_font [BdfFont] the font the copy of the frame draws text with.
    # @param port [Integer] the TCP port.
    # @param host [String] the address to bind, or {TAILSCALE}.
    # @param fps [Numeric] the most frames a second.
    # @param scale [Integer] pixels per LED.
    # @param logger [#call] given a line to log; defaults to standard error.
    # @return [MirroredMatrix, Matrix, FakeMatrix] the matrix to draw on.
    # @raise [ArgumentError] if +fps+ isn't positive.
    # @example
    #   matrix = NhlScoreboard::LivePreview.start(matrix, shadow_font: bdf, port: 8080, host: "0.0.0.0")
    def self.start(matrix, shadow_font:, port:, host: DEFAULT_BIND, fps: DEFAULT_FPS, scale: DEFAULT_SCALE, logger: ->(line) { warn line })
      new(port: port, host: host, fps: fps, scale: scale, logger: logger).start(matrix, shadow_font)
    end

    # @return [PreviewServer] the server the page is served from.
    attr_reader :server

    # @param port [Integer] the TCP port.
    # @param host [String] the address to bind, or {TAILSCALE}.
    # @param fps [Numeric] the most frames a second.
    # @param scale [Integer] pixels per LED.
    # @param logger [#call] given a line to log.
    # @param server [PreviewServer, nil] a server to use in place of a new one; for specs.
    # @param tailscale_address [#call] returns the Tailscale address, or nil while there is none.
    # @param pause [#call] sleeps the given seconds between tries; for specs.
    # @raise [ArgumentError] if +fps+ isn't positive.
    # @example
    #   NhlScoreboard::LivePreview.new(port: 8080)
    def initialize(port:, host: DEFAULT_BIND, fps: DEFAULT_FPS, scale: DEFAULT_SCALE, logger: ->(line) { warn line }, server: nil,
      tailscale_address: TailscaleAddress.method(:current), pause: Kernel.method(:sleep))
      raise ArgumentError, "fps must be above 0, got #{fps}" unless fps.to_f.positive?

      @fps = fps
      @scale = scale
      @once = OncePerKind.new(logger)
      @tailscale = host == TAILSCALE
      @tailscale_address = tailscale_address
      @pause = pause
      # A tailnet server's address is set once one is found; the placeholder is never a wildcard.
      @server = server || PreviewServer.new(port: port, host: @tailscale ? DEFAULT_BIND : host, logger: @once.method(:call),
        allow: (TailscaleAddress.method(:include?) if @tailscale))
      @mutex = Mutex.new
      @wake = ConditionVariable.new
      @latest = nil
    end

    # Opens the port and starts the threads.
    #
    # @param matrix [Matrix, FakeMatrix] the matrix the display would draw on.
    # @param shadow_font [BdfFont] the font the copy of the frame draws text with.
    # @return [MirroredMatrix, Matrix, FakeMatrix] the mirrored matrix, or +matrix+ if the port is unavailable.
    # @example
    #   matrix = preview.start(matrix, bdf)
    def start(matrix, shadow_font)
      if @tailscale
        Thread.new { serve(listen_on_tailnet) }.tap { |t| t.name = "preview-server" }
      else
        listener = begin
          server.listen
        rescue SystemCallError => e
          @once.call("preview: not started, the boards run without it (#{e.class}: #{e.message})")
          return matrix
        end
        announce("trusted home network only")
        Thread.new { serve(listener) }.tap { |t| t.name = "preview-server" }
      end
      Thread.new { encode_frames }.tap do |thread|
        thread.name = "preview-encoder"
        thread.priority = -3 # a shorter slice, so a PNG never holds the drawing back for long
      end
      MirroredMatrix.new(matrix, shadow_font: shadow_font, watched: server.method(:watched?), fps: @fps, sink: method(:submit))
    end

    private

    def announce(audience)
      @once.call("preview: serving frames at http://#{server.host}:#{server.port}/ (no authentication; #{audience})")
    end

    # Waits, however long, until the tailnet address can be bound, and returns the listening socket.
    # Each thing that's wrong is logged once. It never binds anything else in the meantime.
    def listen_on_tailnet
      loop do
        address = @tailscale_address.call
        if address
          server.host = address
          begin
            listener = server.listen
            announce("tailnet only")
            return listener
          rescue SystemCallError => e
            @once.call("preview: can't bind the Tailscale address yet, retrying (#{e.class}: #{e.message})")
          end
        else
          @once.call("preview: waiting for a Tailscale address, retrying; the boards run without it until then")
        end
        @pause.call(RETRY_SECONDS)
      end
    end

    # Hands the newest frame to the encoder, replacing one it hasn't taken. Quick: no encoding.
    def submit(frame)
      @mutex.synchronize do
        @latest = frame
        @wake.signal
      end
    end

    def serve(listener)
      server.serve(listener)
    rescue => e
      @once.call("preview: the server stopped, the boards carry on (#{e.class}: #{e.message})")
    end

    def encode_frames
      loop do
        frame = @mutex.synchronize do
          @wake.wait(@mutex) until @latest
          @latest.tap { @latest = nil }
        end
        begin
          server.publish(frame, scale: @scale)
        rescue => e
          @once.call("preview: a frame failed to encode (#{e.class}: #{e.message})")
        end
      end
    end

    # Logs the first line of each kind (its text before the first colon-paren) and drops repeats, so
    # a flapping browser or a bad frame doesn't fill the journal.
    class OncePerKind
      # @param logger [#call] receives each line that is new.
      def initialize(logger)
        @logger = logger
        @seen = {}
        @mutex = Mutex.new
      end

      # @param line [String] a log line.
      # @return [void]
      def call(line)
        kind = line.sub(/\s*\(.*/m, "")
        fresh = @mutex.synchronize { @seen[kind] ? false : (@seen[kind] = true) }
        @logger.call(line) if fresh
      end
    end
  end
end
