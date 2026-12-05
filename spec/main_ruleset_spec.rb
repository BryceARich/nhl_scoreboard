# frozen_string_literal: true

require "json"
require "yaml"

# Checks the repo's copy of the ruleset on main (.github/rulesets/main.json) and the CODEOWNERS file
# it relies on. The live setting is on GitHub, which specs can't reach.
RSpec.describe "Ruleset on main" do
  root = File.expand_path("..", __dir__)
  ruleset = JSON.parse(File.read(File.join(root, ".github/rulesets/main.json")))
  rules = ruleset.fetch("rules").to_h { |rule| [rule.fetch("type"), rule["parameters"]] }

  it "names no code owner but BryceARich" do
    lines = File.readlines(File.join(root, ".github/CODEOWNERS"), chomp: true)
    entries = lines.map(&:strip).reject { |line| line.empty? || line.start_with?("#") }

    expect(entries.map(&:split)).to eq([["*", "@BryceARich"]])
  end

  it "requires a fresh code owner approval on a pull request" do
    expect(rules.fetch("pull_request")).to include(
      "required_approving_review_count" => 1,
      "require_code_owner_review" => true,
      "dismiss_stale_reviews_on_push" => true,
      "require_last_push_approval" => true
    )
  end

  it "blocks force pushes and deletion" do
    expect(rules.keys).to include("non_fast_forward", "deletion")
  end

  it "requires every CI job, by the name it reports" do
    jobs = YAML.load_file(File.join(root, ".github/workflows/ci.yml")).fetch("jobs")
    required = rules.fetch("required_status_checks").fetch("required_status_checks")

    expect(required.map { |check| check["context"] }).to match_array(jobs.values.map { |job| job["name"] })
  end

  it "lets only the admin role bypass, and only on pull requests" do
    expect(ruleset.fetch("bypass_actors")).to eq(
      [{"actor_id" => 5, "actor_type" => "RepositoryRole", "bypass_mode" => "pull_request"}]
    )
  end
end
