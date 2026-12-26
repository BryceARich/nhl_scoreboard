# frozen_string_literal: true

require_relative "favorites"
require_relative "sound_player"

module Scoreboard
  # Chooses and plays the sound for each team animation event (C1-128, ADR 0188). A sound plays as
  # its animation starts; an event with no animation makes no sound, except the sport's scoring event
  # when an override file for the scoring event is given (C1-30).
  #
  # A sound's file is +<sport>/<event>.wav+ in the sound folder given, else in the committed one
  # (+assets/sounds+), file by file. A missing file means silence. A team's own file, later, goes
  # beside these under +<sport>/teams/<tri_code>/<event>.wav+ (not read yet).
  #
  # @example
  #   sounds = Scoreboard::EventSounds.new(player: Scoreboard::SoundPlayer.new, committed: Scoreboard::EventSounds::DIRECTORY)
  #   sounds.start(event) # as the event's animation starts
  class EventSounds
    # @return [String] the committed sound directory, absolute.
    DIRECTORY = File.expand_path("../../assets/sounds", __dir__)

    # @param player [SoundPlayer, #play] plays a file: +play(file, favorite:)+.
    # @param committed [String, nil] the folder of the repo's sounds, or nil for none (an override file alone).
    # @param override [String, nil] a folder outside the repo whose files win over the committed ones.
    # @param goal_file [String, nil] a file that replaces the sound of the event that has +sound+ set, with or without an animation.
    # @param favorites [Favorites, Hash{Symbol => String}] the favorite teams, by sport.
    # @example
    #   Scoreboard::EventSounds.new(player: player, goal_file: "/home/pi/horn.wav")
    def initialize(player:, committed: nil, override: nil, goal_file: nil, favorites: {})
      @player = player
      @committed = committed
      @override = override
      @goal_file = goal_file
      @favorites = Favorites.from(favorites)
    end

    # Builds the sounds from the command line's flags (+--sounds+, +--sound-dir+, the override-file flag,
    # +--sound-card+), the same for every bin.
    #
    # @param sounds [Boolean] +--sounds+: play the committed sounds.
    # @param sound_dir [String, nil] +--sound-dir+: a folder outside the repo that overrides them file by file.
    # @param goal_sound [String, nil] the override-file flag: a file for the event that has +sound+ set (the sport's scoring event).
    # @param sound_card [String, nil] +--sound-card+: the card's ALSA name.
    # @param favorites [Favorites, Hash{Symbol => String}] the favorite teams.
    # @param player [#play] stands in for the player, for specs.
    # @return [EventSounds, nil] nil when neither +--sounds+ nor an override file is given.
    # @raise [ArgumentError] for +--sound-dir+ without +--sounds+, +--sound-card+ with neither, or a
    #   +--sound-dir+ that isn't a folder.
    # @example
    #   Scoreboard::EventSounds.from_options(sounds: true, sound_card: "Device", favorites: favorites)
    def self.from_options(sounds: false, sound_dir: nil, goal_sound: nil, sound_card: nil, favorites: {}, player: nil)
      raise ArgumentError, "--sound-dir needs --sounds" if sound_dir && !sounds
      raise ArgumentError, "--sound-card needs --sounds or a sound file" if sound_card && !sounds && !goal_sound
      raise ArgumentError, "--sound-dir isn't a folder: #{sound_dir}" if sound_dir && !File.directory?(File.expand_path(sound_dir))
      return nil unless sounds || goal_sound

      new(player: player || SoundPlayer.new(card: sound_card), committed: sounds ? DIRECTORY : nil,
        override: sound_dir && File.expand_path(sound_dir), goal_file: goal_sound && File.expand_path(goal_sound),
        favorites: favorites)
    end

    # Plays the sound of an event whose animation is starting. Never raises and never waits.
    #
    # @param event [GameEvents::Event] the event; +sound+ marks the one that takes the override file.
    # @return [nil]
    # @example
    #   sounds.start(events.first)
    def start(event)
      file = (event.sound && @goal_file) || file_for(event.sport, event.name)
      @player.play(file, favorite: @favorites.team?(event.sport, event.tri_code)) if file
      nil
    end

    # Plays the override file as such an item reaches the ticker with no animation (C1-30);
    # {GameDisplay} calls it for each item once. Silent without it.
    #
    # @return [nil]
    # @example
    #   sounds.play
    def play
      @player.play(@goal_file) if @goal_file
      nil
    end

    # The file an event plays.
    #
    # @param sport [Sport] the event's sport.
    # @param event [String, Symbol] one of {Sport#events}.
    # @return [String, nil] the override's file if there is one, else the committed one; nil for none.
    # @example
    #   sounds.file_for(NHL::SPORT, "win") # => ".../assets/sounds/nhl/win.wav"
    def file_for(sport, event)
      [@override, @committed].compact
        .map { |dir| File.join(dir, sport.key.to_s, "#{event}.wav") }
        .find { |path| File.file?(path) }
    end
  end
end
