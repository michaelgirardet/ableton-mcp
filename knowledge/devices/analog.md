# 30.1 Analog

30.1 Analog
The Analog Instrument.
Analog is a virtual analog synthesizer, created in collaboration with Applied Acoustics Systems. With
this instrument, we have not attempted to emulate a specific vintage analog synthesizer but rather to
combine different features of legendary vintage synthesizers into a modern instrument. Analog
generates sound by simulating the different components of the synthesizer through physical modeling.
This technology uses the laws of physics to reproduce how an object or system produces sound. In the
case of Analog, mathematical equations describing how analog circuits function are solved in real
time. Analog uses no sampling or wavetables; the sound is simply calculated in real time by the CPU
according to the values of each parameter. This sound synthesis method ensures unmatched sound
quality, realism, warmth and playing dynamics.
30.1.1 Architecture and Interface
Analog’s signal flow is shown in the figure below:
Diagram of Analog’s Signal Flow.
The primary sound sources of the synthesizer are two oscillators and a noise generator. These sources
can be independently routed to two different multi-mode filters, which are each connected to an
amplifier. Furthermore, the signal flow can be run through the filters in series or in parallel.
Analog also features two low-frequency oscillators (LFOs) which can modulate the oscillators, filters
and amplifiers. Additionally, each filter and amplifier has its own envelope generator.
The Analog interface consists of two parts: the display surrounded on all sides by the shell. The shell
contains the most important controls for a given section while the display updates to show parameter
visualizations and additional controls for the section selected in the shell. In addition to the synthesis
modules, there is a Global section that contains general performance parameters such as instrument
volume, vibrato and polyphony, as well as an MPE section that includes controls for three MPE
sources: pressure, slide and per-note pitch bend, which make it possible to shape Analog’s sound
using an MPE-enabled controller.
30.1.2 Oscillators
Display and Shell Parameters for the two Oscillators.
Analog’s two oscillators use physical modelling to capture the character of vintage hardware
oscillators. Because they use modelling instead of wavetables, they avoid aliasing.
Each oscillator can be turned on or off independently via the switch labelled Osc 1 or Osc 2 in the
shell, and the oscillator’s output level is adjusted by the slider to the right of this activator.
The F1/F2 slider controls the balance of the oscillator’s output to each of the two filters. When the
slider is at the center position, equal amounts of signal will be sent to both filters. When set all the way
to the top or bottom, signal will only be sent to Filter 1 or Filter 2 respectively.
The Shape chooser selects the oscillator’s waveform. The choices are sine, sawtooth, rectangular and
white noise. When rectangular is selected, the Pulse Width parameter is enabled in the display, which
allows you to change the pulse width of the waveform. Low Width values result in a very narrow
waveform, which tends to sound tinny or “pinched.“ At 100%, the waveform is a perfect square,
resulting in only odd harmonics. The pulse width can also be modulated by an LFO, via the slider next
to Width. Note that this parameter is only enabled when the corresponding LFO is enabled.
The Octave, Semi and Detune knobs in the shell function as coarse and fine tuners. Octave transposes
the oscillator by octaves, while Semi transposes up or down in semitone increments. The Detune knob
adjusts in increments of one cent (up to a maximum of three semitones (300 cents) up or down).
Oscillator pitch can be modulated according to the settings of the Pitch Mod and Pitch Env
parameters in the display. The LFO slider sets the amount that the LFO modulates pitch. Again, this
parameter is only enabled if the LFO is on. The Key slider controls how much the oscillator tuning is
adjusted by changes in MIDI note pitch. The default value of 100% means that the oscillator will
conform to a conventional equal tempered scale. Higher or lower values change the amount of space
between the notes on the keyboard. At 0%, the oscillator is not modulated by note pitch at all. To get
a sense of how this works, try leaving one of the oscillators at 100% and setting the other’s Key
scaling to something just slightly different. Then play scales near middle C. Since C3 will always
trigger the same frequency regardless of the Key value, the oscillators will get farther out of tune with
each other the farther away from C3 you play.
The Pitch Env settings apply a ramp that modulates the oscillator’s pitch over time. Initial sets the
starting pitch of the oscillator while Time adjusts how long it will take for the pitch to glide to its final
value. You can adjust both parameters via the sliders or by adjusting the breakpoints in the envelope
display.
The Sub/Sync parameters in the display allow you to apply either a sub-oscillator or a hard
synchronization mode. When the Mode chooser is set to Sub, the Level slider sets the output level of
an additional oscillator, tuned an octave below the main oscillator. The sub-oscillator produces a
square wave when the main oscillator’s Shape control is set to rectangle or sawtooth and a sine wave
when the main oscillator is set to sine. Note that the sub-oscillator is disabled when the main
oscillator’s Shape is set to white noise.
When the Mode chooser is set to Sync, the oscillator’s waveform is restarted by an internal oscillator
whose frequency is set by the Ratio slider. At 0%, the frequency of the internal oscillator and the
audible oscillator match, so sync has no effect. As you increase the Ratio, the internal oscillator’s rate
increases, which changes the harmonic content of the audible oscillator. For maximum analog
nastiness, try mapping a modulation wheel or other MIDI controller to the Sync ratio.
30.1.3 Noise Generator
Analog’s Noise Generator.
The Noise generator produces white noise and includes its own -6db/octave low-pass filter. The
generator can be turned on or off via the Noise switch in the shell. Its output level is adjusted by the
slider to the right of this activator.
The F1/F2 slider controls the balance of the noise generator’s output to each of the two filters. When
the slider is at the center position, equal amounts of signal will be sent to both filters. When set all the
way to the top or bottom, signal will only be sent to Filter 1 or Filter 2 respectively.
The Color knob sets the frequency of the internal low-pass filter. Higher values result in more high-
frequency content.
Note that Noise has only shell parameters, so adjusting them does not change what is shown in the
display.
30.1.4 Filters
Display and Shell Parameters for the two Filters.
Analog’s two multi-mode filters come equipped with a flexible routing architecture, multiple saturation
options and a variety of modulation possibilities. As with the oscillators, all parameters can be set
independently for each filter.
The Fil 1 and Fil 2 switches in the shell toggle the respective filter on and off. The chooser next to the
filter activator selects the filter type from a selection of 2nd and 4th order low-pass, band-pass, notch,
high-pass and formant filters.
