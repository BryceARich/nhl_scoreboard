# frozen_string_literal: true

require "open3"
require "rbconfig"

RSpec.describe "bin/play_animation" do
  root = File.expand_path("../..", __dir__)

  def run_script(root, *args)
    Open3.capture3(RbConfig.ruby, File.join(root, "bin/play_animation"), *args)
  end

  it "rejects an unknown team with a list of the valid ones" do
    _out, err, status = run_script(root, "XYZ")

    expect(status).not_to be_success
    expect(err).to match(/no team "XYZ"; the teams are ANA/)
  end

  it "rejects an unknown event with a list of the valid ones" do
    _out, err, status = run_script(root, "COL", "dance")

    expect(status).not_to be_success
    expect(err).to include("the events are goal, win, power_play, penalty_kill")
  end

  it "shows its usage with no team" do
    _out, err, status = run_script(root)

    expect(status).not_to be_success
    expect(err).to include("usage: bin/play_animation")
  end

  it "needs --preview for the preview options, and not with --serve" do
    _out, err, status = run_script(root, "COL", "--preview-bind", "0.0.0.0")
    expect(status).not_to be_success
    expect(err).to include("need --preview PORT")

    _out, err, status = run_script(root, "COL", "--preview", "8080", "--serve", "8081")
    expect(status).not_to be_success
    expect(err).to include("--preview is for the real panels")
  end

  it "looks teams and events up in the sport given" do
    _out, err, status = run_script(root, "COL", "--sport", "nfl")
    expect(status).not_to be_success
    expect(err).to match(/no team "COL"; the teams are ARI/)

    _out, err, status = run_script(root, "DAL", "goal", "--sport", "nfl")
    expect(status).not_to be_success
    expect(err).to include("the events are touchdown, field_goal")
  end
end
