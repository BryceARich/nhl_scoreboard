# frozen_string_literal: true

require "open3"

# Checks the Pi service files and script/pi/provision without installing anything. The Pi itself
# is checked by hand (docs/RESUME.md, "Running on boot").
RSpec.describe "Pi provisioning" do
  root = File.expand_path("..", __dir__)
  unit = File.read(File.join(root, "deploy/scoreboard.service"))
  logrotate = File.read(File.join(root, "deploy/scoreboard.logrotate"))

  def directives(text)
    text.lines.map(&:strip).reject { |line| line.empty? || line.start_with?("#") || line.start_with?("[") }
  end

  it "starts after the network is up, and restarts however often it fails" do
    lines = directives(unit)

    expect(lines).to include("Wants=network-online.target", "After=network-online.target")
    expect(lines).to include("Restart=always", "StartLimitIntervalSec=0")
    expect(lines).to include("WantedBy=multi-user.target")
  end

  it "runs bin/scoreboard from the checkout, with its flags read from the env file" do
    exec_start = directives(unit).find { |line| line.start_with?("ExecStart=") }

    # $SCOREBOARD_ARGS, not ${...}: systemd splits $VAR on spaces, so each flag is an argument.
    expect(exec_start).to eq("ExecStart=@BUNDLE@ exec @RUBY@ bin/scoreboard @FONT@ $SCOREBOARD_ARGS")
    expect(directives(unit)).to include("WorkingDirectory=@APP_DIR@", "EnvironmentFile=/etc/scoreboard.env")
  end

  it "appends to the log that logrotate rotates" do
    output = directives(unit).find { |line| line.start_with?("StandardOutput=") }

    expect(output).to eq("StandardOutput=append:/var/log/scoreboard/scoreboard.log")
    expect(logrotate).to include("/var/log/scoreboard/*.log {")
    expect(directives(logrotate)).to include("copytruncate", "daily")
  end

  it "has a provision script that sets the settings, the CPU and the kernel command line" do
    text = File.read(File.join(root, "script/pi/provision"))

    expect(text).to include("--boards", "--columns", "--dwell", "--delay", "--stat-seconds", "--refresh-limit", "--isolcpus")
    expect(text).to include("--preview", "--preview-bind", "--preview-fps")
    expect(text).to include("--sounds", "--sound-dir", "--goal-sound", "--sound-card")
    expect(text).to include("/boot/firmware/cmdline.txt", "CPUAffinity=", "SCOREBOARD_ARGS=")
  end

  it "has a provision script that takes the panel layout and checks it" do
    text = File.read(File.join(root, "script/pi/provision"))

    expect(text).to include("--led-rows", "--led-cols", "--led-chain", "--led-parallel", "--led-pixel-mapper")
    expect(text).to include("bin/scoreboard \"$font\"", "--check")
  end

  it "has a provision script that refuses bad panel flags before installing anything" do
    script = File.join(root, "script/pi/provision")
    _stdout, stderr, status = Open3.capture3(script, "--font", "x.bdf", "--led-pixel-mapper", "U-mapper; Rotate:90")

    expect(status).not_to be_success
    expect(stderr).to include("--led-pixel-mapper takes mappers without spaces")
    expect(Open3.capture3(script, "--font", "x.bdf", "--led-chain", "0")[1]).to include("--led-chain takes a whole number")
  end

  it "has a provision script that parses and refuses to run as root" do
    script = File.join(root, "script/pi/provision")
    stdout, stderr, status = Open3.capture3("bash", "-n", script)

    expect(status).to be_success, stderr
    expect(stdout).to be_empty
    expect(File.executable?(script)).to be(true)
    expect(File.read(script)).to include("if [ \"$(id -u)\" -eq 0 ]; then")
  end

  it "installs Tailscale on request, signs nothing in, and never reads or writes an auth key" do
    script = File.join(root, "script/pi/provision")
    text = File.read(script)
    _out, err, status = Open3.capture3("bash", script, "--tailscale", "--bogus")

    expect(text).to include("--tailscale", "sudo apt-get install -y tailscale", "sudo tailscale up")
    expect(text).not_to match(/authkey|auth-key|auth_key|TS_AUTHKEY|tskey/i)
    expect(text).not_to match(/tailscale up\s+--/)
    expect(status).not_to be_success
    expect(err).to include("unknown argument")
  end
end
