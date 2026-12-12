# frozen_string_literal: true

require "ipaddr"
require "open3"

module NhlScoreboard
  # This machine's address on the tailnet (C1-36, ADR 0078), as `tailscale ip -4` reports it.
  # Only addresses in Tailscale's range count, so a surprising answer is never bound.
  #
  # @example
  #   NhlScoreboard::TailscaleAddress.current # => "100.101.102.103", or nil while Tailscale is down
  module TailscaleAddress
    # @return [IPAddr] the range Tailscale gives IPv4 addresses from.
    RANGE = IPAddr.new("100.64.0.0/10")

    # Asks the `tailscale` command for this machine's IPv4 address.
    #
    # @param run [#call] runs the command and returns its output and status, as `Open3.capture2e`.
    # @return [String, nil] the address, or nil if Tailscale isn't installed, running or signed in.
    # @example
    #   NhlScoreboard::TailscaleAddress.current
    def self.current(run: Open3.method(:capture2e))
      output, status = run.call("tailscale", "ip", "-4")
      return unless status.success?

      output.lines.map(&:strip).find { |line| include?(line) }
    rescue SystemCallError
      nil
    end

    # Whether +address+ is a single IPv4 address in Tailscale's range.
    #
    # @param address [String] an IP address.
    # @return [Boolean] true for a tailnet address; false for anything else, including nonsense.
    # @example
    #   NhlScoreboard::TailscaleAddress.include?("192.168.1.20") # => false
    def self.include?(address)
      address.match?(/\A\d+(\.\d+){3}\z/) && RANGE.include?(IPAddr.new(address))
    rescue IPAddr::Error
      false
    end
  end
end
