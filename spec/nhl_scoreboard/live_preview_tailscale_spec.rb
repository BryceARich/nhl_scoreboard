# frozen_string_literal: true

require "socket"
require_relative "../../lib/nhl_scoreboard"

RSpec.describe NhlScoreboard::LivePreview, "on the Tailscale address" do
  let(:settings) { NhlScoreboard::MatrixSettings.new(rows: 8, cols: 16, chain_length: 1) }
  let(:matrix) { NhlScoreboard::FakeMatrix.new(settings) }
  let(:font) { NhlScoreboard::BdfFont.load(File.expand_path("../fixtures/tiny.bdf", __dir__)) }
  let(:log) { Queue.new }
  let(:lines) { Array.new(log.size) { log.pop } }

  # A server that records what it was asked to bind, without opening a socket.
  let(:server) do
    Class.new do
      attr_accessor :host
      attr_reader :port, :bound, :served

      def initialize(failures)
        @port = 8080
        @host = "127.0.0.1"
        @failures = failures
        @bound = []
        @served = Queue.new
      end

      def listen
        @bound << host
        raise Errno::EADDRNOTAVAIL if (@failures -= 1) >= 0

        :listener
      end

      def serve(listener) = @served << listener

      def watched? = false
    end.new(bind_failures)
  end
  let(:bind_failures) { 0 }

  def start(addresses, pauses)
    preview = described_class.new(port: 8080, host: "tailscale", server: server, logger: ->(line) { log << line },
      tailscale_address: -> { addresses.shift }, pause: ->(seconds) { pauses << seconds })
    preview.start(matrix, font)
  end

  it "retries a missing address, logging it once, then binds only the tailnet address" do
    pauses = []
    mirrored = start([nil, nil, nil, "100.101.102.103"], pauses)

    expect(mirrored).to be_a(NhlScoreboard::MirroredMatrix)
    expect(server.served.pop).to eq(:listener)
    expect(server.bound).to eq(["100.101.102.103"])
    expect(pauses).to eq([10, 10, 10])
    expect(lines.grep(/waiting for a Tailscale address/).size).to eq(1)
    expect(lines.grep(%r{serving frames at http://100\.101\.102\.103:8080/ .*tailnet only}).size).to eq(1)
  end

  context "when the address can't be bound yet" do
    let(:bind_failures) { 2 }

    it "retries the same address, never another, logging it once" do
      start(["100.101.102.103"] * 3, [])

      expect(server.served.pop).to eq(:listener)
      expect(server.bound).to eq(["100.101.102.103"] * 3)
      expect(lines.grep(/can't bind the Tailscale address/).size).to eq(1)
    end
  end

  it "starts from an address that is never a wildcard, and answers tailnet clients only" do
    preview = described_class.new(port: 0, host: "tailscale", logger: ->(line) { log << line })

    expect(preview.server.host).to eq("127.0.0.1")
    listener = preview.server.listen
    thread = Thread.new { preview.server.serve(listener) }
    client = TCPSocket.new("127.0.0.1", preview.server.port)
    client.write("GET / HTTP/1.1\r\n\r\n")
    answer = begin
      client.read
    rescue Errno::ECONNRESET
      ""
    end

    expect(answer).to eq("") # 127.0.0.1 isn't a tailnet address, so it stands in for a LAN client
  ensure
    thread&.kill
    client&.close
    listener&.close
  end
end
