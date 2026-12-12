# frozen_string_literal: true

require_relative "../../lib/nhl_scoreboard"

RSpec.describe NhlScoreboard::TailscaleAddress do
  def answering(output, success: true)
    status = Struct.new(:success?).new(success)
    ->(*command) {
      expect(command).to eq(["tailscale", "ip", "-4"])
      [output, status]
    }
  end

  it "returns the address the tailscale command prints" do
    expect(described_class.current(run: answering("100.101.102.103\n"))).to eq("100.101.102.103")
  end

  it "returns nil while Tailscale is signed out, stopped or not installed" do
    expect(described_class.current(run: answering("NeedsLogin\n", success: false))).to be_nil
    expect(described_class.current(run: ->(*) { raise Errno::ENOENT, "tailscale" })).to be_nil
  end

  it "never returns a wildcard or an address outside the tailnet" do
    ["0.0.0.0", "192.168.1.20", "127.0.0.1", "100.128.0.1", "", "warning: 100.64.0.1"].each do |output|
      expect(described_class.current(run: answering("#{output}\n"))).to be_nil, output
    end
  end
end
