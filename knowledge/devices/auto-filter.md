# 28.2 Auto Filter

28.2 Auto Filter
The Auto Filter Effect.
Auto Filter is a filtering effect that modifies the incoming sound by applying frequency-selective filters.
It offers various filter types and filter circuit types that emulate classic analog filters. The device’s LFO
modulation and envelope follower help create dynamic, tone-sculpting effects. The envelope follower
can respond to the filtered signal itself or to an external sidechain input.
28.2.1 Filter Types
You can use the Filter Type chooser to select a filter from ten available types: Low-pass, High-pass,
Band-pass, Notch, Morph, DJ, Comb, Resampling, Notch + LP, and Vowel.
The Filter Type Chooser.
The Low-pass filter attenuates frequencies above the cutoff. You can use it to reduce brightness or
remove high-frequency content. You can switch the filter between 12 and 24 dB slopes.
High-pass allows frequencies above the cutoff frequency to pass while attenuating lower frequencies.
It can be useful for removing low-frequency rumble or thinning out sounds. You can switch the filter
between 12 and 24 dB slopes.
The Band-pass filter allows only a specific range of frequencies around the cutoff to pass, attenuating
both lower and higher frequencies outside this range. This can be used to isolate a portion of the
spectrum or create resonant, focused tones. You can switch the filter between 12 and 24 dB slopes.
Notch attenuates a narrow frequency range while leaving the surrounding frequencies largely
unaffected. You can use it to remove specific frequencies or create subtle phasing-like effects. You can
switch the filter between 12 and 24 dB slopes.
The Morph filter allows continuous morphing between low-pass and high-pass filtering, with band-
pass behavior in between. It has four filter slopes you can choose from: 6, 12, 24, and 48 dB.
The DJ filter combines low-pass and high-pass filtering into a single bipolar control, similar to certain
DJ mixer. Using values above zero filters out low frequencies and emphasizes high frequencies, while
using values below zero filters out high frequencies and emphasizes low frequencies. Note that filter
resonance is also affected: values near 0.0% result in a small boost of the emphasized frequencies,
which grows progressively larger as values approach -100% or 100%.
Comb produces a series of peaks or notches across the frequency spectrum and can produce flanger-
like effects when modulated.
The Vowel filter shapes the sound to resemble the human voice by emphasizing certain formants.
The Resampling filter reduces high-frequency content by continuously resampling the signal at a rate
determined by the cutoff frequency, resulting in aliasing and sampling degradation.
Notch + LP combines a notch filter with a low-pass filter, allowing a narrow frequency range to be
attenuated while simultaneously rolling off high frequencies. You can switch the filter between 12 and
24 dB slopes.
The selected filter’s cutoff frequency is set via the Freq control above the Filter Type chooser. Note that
the DJ filter does not include Freq and instead comes with the Control knob, which allows you to
smoothly transition the device between low-pass and high-pass filtering. The Vowel filter comes with
the Pitch control instead of Freq; you can use it to set the number of semitones by which the formants
are shifted up or down.
Most filter types come with a Res (Resonance) control, which you can use to define the amount of
emphasis at the cutoff frequency. The control has no effect when using the Resampling filter type and is
grayed out to indicate this. The Vowel filter comes with the Formant control instead; use it to set the
position within the vowel spectrum corresponding to the vowels a, e, i, o, and u.
The Morph, Comb, Notch + LP, and Vowel filters include an additional Morph control, whose value
determines how the selected filter’s character changes across the control’s range. You can use the
control to smoothly transition between different types of filtering, with the effect depending on the filter
type:
For the Morph filter, low Morph values result in low-pass filtering, mid-range values produce
band-pass filtering, and high values result in high-pass filtering.
For the Comb filter, you can shift the filter between either the peaks (at low Morph values) or
notches (at high Morph values) that appear at multiples of the set cutoff frequency.
For the Notch + LP filter, you can move the position of the notch relative to the low-pass cutoff.
At low Morph values, the notch occurs further away from the cutoff, and moves progressively
closer to the cutoff as you increase the control’s value. At 100%, the notch is located at the
cutoff.
For the Vowel filter, you can use the Morph control to increasingly normalize the gain of the
formants.
28.2.2 Filter Display
The display in the middle of the device shows the filter curve for the selected filter type, the modulated
filter curves for the left and right channels, as well as the real-time signal spectrum for the output. You
can drag the handle to change the value of the Freq and Res controls (or, for the Vowel filter, Pitch
and Formant respectively).
The controls below the display are divided into two sections: LFO controls and the Envelope control.
Each section also comes with a set of parameters shown at the bottom of the display whenever the
section is selected.
Auto Filter’s Display with Envelope Parameters Visible.
28.2.3 LFO Controls
Auto Filter’s LFO Controls.
Auto Filter can apply independent LFO modulation to the left and right channels, allowing the
modulation to be offset across the stereo field. Use the LFO Stereo Mode toggle at the bottom of the
display to switch between two stereo offset modes: Phase and Spin.
Phase keeps both LFOs at the same frequency, but can set the two LFO waveforms out of phase with
each other, creating stereo movement. The left and right modulation channels can be offset in degrees
using the LFO Phase control. At 180°, the channels are perfectly out of phase, so that when one LFO
reaches its peak, the other is at its minimum. The Spin mode detunes the two LFO rates relative to each
