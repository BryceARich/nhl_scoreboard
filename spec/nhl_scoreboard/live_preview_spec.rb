# frozen_string_literal: true

require "net/http"
require "socket"
require_relative "../../lib/nhl_scoreboard"

RSpec.describe NhlScoreboard::LivePreview do
  let(:settings) { NhlScoreboard::MatrixSettings.new(rows: 8, cols: 16, chain_length: 1) }
  let(:matrix) { NhlScoreboard::FakeMatrix.new(settings) }
  let(:font) { NhlScoreboard::BdfFont.load(File.expand_path("../fixtures/tiny.bdf", __dir__)) }
  let(:log) { [] }
  let(:logger) { ->(line) { log << line } }

  def get(port, path)
    Net::HTTP.get_response(URI("http://127.0.0.1:#{port}#{path}"))
  end

  def wait_for(timeout: 3)
    deadline = Time.now + timeout
    sleep 0.01 until yield || Time.now > deadline
  end

  def draw(mirrored, back)
    back.fill(0, 0, 0)
    back.set_pixel(2, 3, 0, 255, 0)
    mirrored.swap_on_vsync(back)
  end

  it "serves the last swapped frame to a viewer, and encodes nothing before one asks" do
    mirrored = described_class.start(matrix, shadow_font: font, port: 0, fps: 100, logger: logger)
    port = mirrored.instance_variable_get(:@watched).receiver.port
    encoded = 0
    allow_any_instance_of(NhlScoreboard::FakeCanvas).to receive(:to_png).and_wrap_original { |m, *a, **k|
      encoded += 1
      m.call(*a, **k)
    }
    back = mirrored.offscreen_canvas
    3.times { back = draw(mirrored, back) }

    expect(encoded).to eq(0)
    expect(get(port, "/frame.png").code).to eq("503") # the first ask makes this a viewer

    deadline = Time.now + 3
    response = nil
    while Time.now < deadline
      back = draw(mirrored, back)
      sleep 0.02
      response = get(port, "/frame.png")
      break if response.code == "200"
    end

    expect(response.code).to eq("200")
    expect(response.body.b).to start_with("\x89PNG".b)
  end

  it "keeps the boards running when the port is in use, logging it once" do
    taken = TCPServer.new("127.0.0.1", 0)
    port = taken.addr[1]

    result = described_class.start(matrix, shadow_font: font, port: port, logger: logger)

    expect(result).to equal(matrix)
    expect(log.size).to eq(1)
    expect(log.first).to include("not started")
  ensure
    taken&.close
  end

  it "binds 127.0.0.1 unless told otherwise" do
    preview = described_class.new(port: 0, logger: logger)

    expect(preview.server.host).to eq("127.0.0.1")
    expect(described_class::DEFAULT_BIND).to eq("127.0.0.1")
    expect(described_class::DEFAULT_FPS).to eq(4)
  end

  it "survives a client that connects and drops" do
    mirrored = described_class.start(matrix, shadow_font: font, port: 0, logger: logger)
    port = mirrored.instance_variable_get(:@watched).receiver.port
    socket = TCPSocket.new("127.0.0.1", port)
    socket.write("GET /frame.png HTTP/1.1\r\n")
    socket.close

    expect(get(port, "/").code).to eq("200")
  end

  it "opens no socket until it is started" do
    allow(TCPServer).to receive(:new).and_call_original

    described_class.new(port: 0, logger: logger)

    expect(TCPServer).not_to have_received(:new)
  end

  it "logs a repeated drop once" do
    once = described_class::OncePerKind.new(logger)
    3.times { |i| once.call("preview: dropped a client connection (Errno::EPIPE: try #{i})") }

    expect(log.size).to eq(1)
  end
end
