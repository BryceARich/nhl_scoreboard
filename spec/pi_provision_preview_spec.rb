# frozen_string_literal: true

require "open3"
require "tmpdir"
require "fileutils"

# Runs script/pi/provision from a copy of the checkout, with sudo, mise, git and make stubbed, and
# reads the settings it would have written. Nothing is installed.
RSpec.describe "script/pi/provision preview settings" do
  root = File.expand_path("..", __dir__)

  def stub(path, body)
    FileUtils.mkdir_p(File.dirname(path))
    File.write(path, "#!/bin/sh\n#{body}\n")
    File.chmod(0o755, path)
  end

  def provision(root, *flags)
    Dir.mktmpdir do |dir|
      app = File.join(dir, "app")
      FileUtils.mkdir_p(File.join(app, "script/pi"))
      FileUtils.cp(File.join(root, "script/pi/provision"), File.join(app, "script/pi/provision"))
      FileUtils.cp_r(File.join(root, "deploy"), app)
      File.write(File.join(dir, "font.bdf"), "")
      stub(File.join(app, "bin/setup"), ":")
      stubs = File.join(dir, "stubs")
      stub(File.join(stubs, "bundle"), ":")
      stub(File.join(stubs, "mise"), "echo #{stubs}/bundle")
      stub(File.join(stubs, "git"), ":")
      stub(File.join(stubs, "make"), ":")
      stub(File.join(stubs, "sudo"), %([ "$1" = tee ] && cat > "#{dir}/$(basename "$2")"; exit 0))
      env = {"PATH" => "#{stubs}:#{ENV["PATH"]}", "HOME" => dir}
      out, err, status = Open3.capture3(env, File.join(app, "script/pi/provision"), "--font", File.join(dir, "font.bdf"), *flags)
      written = File.join(dir, "nhl-scoreboard.env")
      [out + err, status, (File.read(written)[/^NHL_SCOREBOARD_ARGS=(.*)$/, 1] if File.exist?(written))]
    end
  end

  it "passes the Tailscale bind to the service, never 0.0.0.0" do
    output, status, args = provision(root, "--preview", "8080", "--preview-tailscale")

    expect(status).to be_success, output
    expect(args).to eq("--preview 8080 --preview-bind tailscale")
    expect(args).not_to include("0.0.0.0")
  end

  it "leaves the settings as they were without the flag" do
    expect(provision(root, "--preview", "8080")[2]).to eq("--preview 8080")
    expect(provision(root, "--preview", "8080", "--preview-bind", "0.0.0.0")[2]).to eq("--preview 8080 --preview-bind 0.0.0.0")
    expect(provision(root)[2]).to eq("")
  end

  it "refuses the flag without a port, with a second address, or on an install-only run" do
    [["--preview-tailscale"], ["--preview", "8080", "--preview-tailscale", "--preview-bind", "0.0.0.0"]].each do |flags|
      output, status, args = provision(root, *flags)

      expect(status).not_to be_success, output
      expect(args).to be_nil
    end
    expect(Open3.capture3(File.join(root, "script/pi/provision"), "--tailscale", "--preview-tailscale")[2]).not_to be_success
  end
end
