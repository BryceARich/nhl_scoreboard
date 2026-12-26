# frozen_string_literal: true

require "fileutils"
require "open3"
require "tmpdir"

# Runs script/pi/provision against a scratch folder instead of the Pi's own files, with sudo,
# systemctl, mise and the app stubbed. Covers a fresh Pi and one with the service from before the
# rename (C1-74, ADR 0157). A real Pi is for the maintainer.
RSpec.describe "Provisioning a fresh Pi and one with the old service" do
  root = File.expand_path("..", __dir__)

  around { |example| Dir.mktmpdir { |dir| (@dir = dir) && example.run } }

  let(:sysroot) { File.join(@dir, "pi") }
  let(:app) { File.join(@dir, "app") }
  let(:calls) { File.exist?(File.join(@dir, "calls")) ? File.readlines(File.join(@dir, "calls"), chomp: true) : [] }

  before do
    %w[etc/systemd/system etc/logrotate.d var/log usr/local/lib].each { |path| FileUtils.mkdir_p(File.join(sysroot, path)) }
    write("usr/local/lib/librgbmatrix.so", "")
    FileUtils.mkdir_p([File.join(app, "bin"), File.join(app, "script/pi"), File.join(@dir, "stubs")])
    FileUtils.cp_r(File.join(root, "deploy"), app)
    FileUtils.cp(File.join(root, "script/pi/provision"), File.join(app, "script/pi"))
    File.write(File.join(@dir, "font.bdf"), "")
    executable(File.join(app, "bin/setup"), "exit 0")
    stub_command("id", "echo 1000")
    stub_command("sudo", 'exec "$@"')
    stub_command("mise", "echo \"#{@dir}/stubs/$2\"")
    stub_command("bundle", "exit 0")
    stub_command("systemctl", "echo \"$*\" >> \"#{@dir}/calls\"")
  end

  def executable(path, body)
    File.write(path, "#!/bin/sh\n#{body}\n")
    FileUtils.chmod(0o755, path)
  end

  def stub_command(name, body) = executable(File.join(@dir, "stubs", name), body)

  def write(path, text)
    FileUtils.mkdir_p(File.dirname(File.join(sysroot, path)))
    File.write(File.join(sysroot, path), text)
  end

  def read(path) = File.read(File.join(sysroot, path))

  def provision(*flags)
    env = {"PATH" => "#{@dir}/stubs:#{ENV["PATH"]}", "PROVISION_SYSROOT" => sysroot}
    out, status = Open3.capture2e(env, File.join(app, "script/pi/provision"), "--font", File.join(@dir, "font.bdf"), *flags)
    [out, status.success?]
  end

  def provision!(*flags)
    out, ok = provision(*flags)
    expect(ok).to be(true), out
  end

  def old_names = Dir.glob(File.join(sysroot, "**/*nhl-scoreboard*"))

  def install_old_service(args: "--boards 2 --columns 2 --dwell 12.5", favorite: "COL")
    write("etc/systemd/system/nhl-scoreboard.service", "[Service]\n")
    write("etc/systemd/system/nhl-scoreboard.service.d/cpu.conf", "[Service]\nCPUAffinity=3\n")
    write("etc/logrotate.d/nhl-scoreboard", "")
    write("etc/nhl-scoreboard.env", "NHL_FAVORITE_TEAM=#{favorite}\nNHL_SCOREBOARD_ARGS=#{args}\n")
    write("var/log/nhl-scoreboard/scoreboard.log", "old line\n")
  end

  context "with a fresh Pi" do
    it "installs only the scoreboard service, with its settings" do
      provision!("--favorite", "COL", "--boards", "2")

      expect(read("etc/scoreboard.env")).to eq("NHL_FAVORITE_TEAM=COL\nSCOREBOARD_ARGS=--boards 2\n")
      # The script writes the path it was run by, not its symlink-resolved form: on a Mac the scratch
      # folder is under /var, which is really /private/var.
      expect(read("etc/systemd/system/scoreboard.service")).to include("WorkingDirectory=#{app}", "EnvironmentFile=/etc/scoreboard.env")
      expect(File).to exist(File.join(sysroot, "etc/logrotate.d/scoreboard"))
      expect(File).to be_directory(File.join(sysroot, "var/log/scoreboard"))
      expect(calls).to eq(["daemon-reload", "enable scoreboard.service", "restart scoreboard.service"])
    end

    it "keeps each sport's favorite in its own variable with both sports" do
      provision!("--sports", "nhl,nfl", "--favorite", "nhl:COL,nfl:KC")

      expect(read("etc/scoreboard.env")).to eq("NHL_FAVORITE_TEAM=COL\nNFL_FAVORITE_TEAM=KC\nSCOREBOARD_ARGS=--sports nhl,nfl\n")
      expect(provision("--sports", "nhl,nfl", "--favorite", "COL").last).to be(false)
    end

    it "writes the NFL's favorite under its own name, two letters and all" do
      provision!("--sports", "nfl", "--favorite", "KC")

      expect(read("etc/scoreboard.env")).to eq("NFL_FAVORITE_TEAM=KC\nSCOREBOARD_ARGS=--sports nfl\n")
    end

    it "refuses a sport it doesn't have, and a two-letter NHL code" do
      expect(provision("--sports", "mlb").last).to be(false)
      expect(provision("--favorite", "KC").last).to be(false)
    end

    it "puts a setting back to its default when a later run leaves its flag out" do
      provision!("--favorite", "COL", "--boards", "2")
      provision!("--favorite", "COL")

      expect(read("etc/scoreboard.env")).to eq("NHL_FAVORITE_TEAM=COL\nSCOREBOARD_ARGS=\n")
    end
  end

  context "with the old service installed" do
    it "removes the old service before it starts the new one" do
      install_old_service
      provision!

      expect(old_names).to be_empty
      expect(calls).to eq(["disable --now nhl-scoreboard.service", "daemon-reload", "enable scoreboard.service", "restart scoreboard.service"])
    end

    it "carries over the settings, the CPU and the logs" do
      mapper = "Remap:128,64|0,0s|64,0s;Rotate:90"
      install_old_service(args: "--boards 2 --columns=2 --dwell 12.5 --led-pixel-mapper #{mapper}")
      provision!

      expect(read("etc/scoreboard.env")).to eq("NHL_FAVORITE_TEAM=COL\nSCOREBOARD_ARGS=--boards 2 --columns 2 --dwell 12.5 --led-pixel-mapper #{mapper}\n")
      expect(read("etc/systemd/system/scoreboard.service.d/cpu.conf")).to include("CPUAffinity=3")
      expect(read("var/log/scoreboard/scoreboard.log")).to eq("old line\n")
    end

    it "lets a flag win over the old setting" do
      install_old_service
      provision!("--favorite", "VGK", "--boards", "4")

      expect(read("etc/scoreboard.env")).to eq("NHL_FAVORITE_TEAM=VGK\nSCOREBOARD_ARGS=--boards 4 --columns 2 --dwell 12.5\n")
    end

    it "reads quoted and empty settings" do
      install_old_service(args: '"--boards 2"', favorite: "")
      provision!

      expect(read("etc/scoreboard.env")).to eq("NHL_FAVORITE_TEAM=\nSCOREBOARD_ARGS=--boards 2\n")
    end

    it "changes nothing when it finds a setting it can't carry over" do
      install_old_service(args: "--boards 2 --brightness 50")
      out, ok = provision

      expect(ok).to be(false)
      expect(out).to include("can't carry over '--brightness'")
      expect(calls).to be_empty
      expect(File).to exist(File.join(sysroot, "etc/nhl-scoreboard.env"))
      expect(File).not_to exist(File.join(sysroot, "etc/scoreboard.env"))
    end

    it "keeps the old settings when the old service won't stop, and finishes on the next run" do
      install_old_service
      stub_command("systemctl", "exit 1")
      expect(provision.last).to be(false)
      expect(File).to exist(File.join(sysroot, "etc/nhl-scoreboard.env"))

      stub_command("systemctl", "exit 0")
      provision!
      expect(old_names).to be_empty
      expect(read("etc/scoreboard.env")).to include("--boards 2 --columns 2 --dwell 12.5")
      expect(read("etc/systemd/system/scoreboard.service.d/cpu.conf")).to include("CPUAffinity=3")
    end
  end
end
