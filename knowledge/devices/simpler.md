# 30.11 Simpler

30.11 Simpler
The Simpler Instrument.
Simpler is an instrument that integrates the basic elements of a sampler with a set of classic synthesizer
parameters. A Simpler voice plays a user-defined region of a sample, which is in turn processed by
envelope, filter, LFO, volume and pitch components. But unlike a conventional sampler, Simpler
includes some unique functionality inherited from Live’s clips. Specifically, Simpler can play back
samples using Live’s warping. Warped samples will play back at the tempo of your Set, regardless of
which note you play. Warping in Simpler works in much the same way as it does in audio clips, and
bringing a warped clip into Simpler from an audio track, the browser, or your desktop preserves your
manual warp settings. For more information about warping, see the Audio Clips, Tempo, and Warping
chapter.
Simpler’s interface is divided into two sections: the Sample and Controls tabs. To get an even better
view, you can toggle the location of the Sample controls between the device chain and Live’s main
window by clicking the button in Simpler’s title bar. When using this expanded view, the
parameters in the Controls tab fill Simpler in the Device View.
The Sample Tab displays the sample waveform. Samples can be dragged into Simpler either directly
from the browser, or from the Session or Arrangement View in the form of clips. In the latter case,
Simpler will use only the section of the sample demarcated by the clip’s start/end or loop markers.
Any adjustments that have been made to a clip’s Warp Markers and other warping properties will be
retained when dragging a clip into Simpler. Samples can be replaced by dragging in a new sample,
or by activating the Hot-Swap button in the lower-right corner of the waveform display.
Hot-Swapping a Sample.
To zoom in the sample waveform, scroll with the mousewheel or trackpad while holding the Ctrl
(Win) / Cmd (Mac) modifier.
30.11.1 Playback Modes
The most important parameter that determines how Simpler will treat samples is the mode switch,
which is used to choose one of Simpler’s three playback modes. This switch is found on the left side of
the Sample tab or along the bottom of the expanded sample view.
Mode Switch in the Sample Tab.
Mode Switch in the Expanded View.
Classic Playback Mode is the default mode when using Simpler, and is optimized for creating
“conventional” melodic and harmonic instruments using pitched samples. It features a complete
ADSR envelope and supports looping, allowing for samples to sustain as long as a note is held
down. Classic Mode is polyphonic by default.
One-Shot Playback Mode is exclusively for monophonic playback, and is optimized for use
with one-shot drum hits or short sampled phrases. This mode has simplified envelope controls
and does not support looping. By default, the entire sample will play back when a note is
triggered, regardless of how long the note is held.
Slicing Playback Mode non-destructively slices the sample so that the individual slices can be
played back chromatically. You can create and move slices manually, or choose from a number
of different options for how Simpler will automatically create slices. This mode is ideal for
working with rhythmic drum breaks.
30.11.1.1 Classic Playback Mode
The Sample Tab in Classic Playback Mode.
In Classic Playback Mode, the various sample position controls change which region of the sample
you play back. These controls include the Start and Length parameters as well as the two “flags” that
appear in the waveform display. The left flag sets the absolute position in the sample from which
playback can start, while the End control sets where playback can end. Start and Length are then
represented in percentages of the total sample length enabled by the flags. For example, a Length
value of 50% will play exactly half of the region between the flags. The Loop slider determines how
much of the available sample will loop. This parameter is only active if the Loop switch is enabled.
It’s possible to create sustaining loops that are so short they take on a glitchy or granular character, or
even take on a pitch as a result of looping at audio rates. While this might be exactly the effect you
want, it can cause very high CPU loads, particularly when working with the Complex or Complex Pro
Warp Modes.
Quite often, you’ll start with a longer region of a sample and end up using only a small part of it.
Simpler’s waveform display can be zoomed and panned just as in other parts of Live — drag
vertically or scroll with the mousewheel or trackpad while holding the Ctrl (Win) / Cmd (Mac)
modifier to zoom, and drag horizontally to pan different areas of the sample into view. Zooming
works the same in all three playback modes.
Pressing the Loop On/Off button determines whether or not the sample will loop when a note is held
down. It is possible for glitches or pops to occur between a looped sample’s start and end points due
to the discontinuity in waveform amplitude (i.e., the sample’s loudness). The Snap switch will help
mitigate these by forcing Simpler’s loop and region markers to snap to zero-crossing points in the
sample (points where the amplitude is zero). Snapping is based on the left channel of stereo samples.
It is therefore still possible, even with Snap activated, to encounter glitches with stereo samples.
The transition from loop end to loop start can be smoothed with the Fade control, which crossfades the
two points. This method is especially useful when working with long, textural samples.
The Gain slider allows you to boost or cut the level of the sample. Note that this is a separate gain
stage from Simpler’s Volume knob, which determines the final output level of the entire instrument
(after processing through Simpler’s filter). This parameter is available in all three playback modes.
The Voices parameter sets the maximum number of voices that Simpler can play simultaneously. If
more voices are needed than have been allocated by the Voices chooser, “voice stealing“ will take
place, in which the oldest voice(s) will be dropped in favor of those that are new. For example, if your
Voices parameter is set to 8, and ten voices are all vying to be played, the two oldest voices will be
dropped. (Simpler does try to make voice stealing as subtle as possible.)
With Retrig enabled, a note that is already sustaining will be cut off if the same note is played again. If
