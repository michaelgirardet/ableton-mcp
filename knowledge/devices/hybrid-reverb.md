# 28.23 Hybrid Reverb

28.23 Hybrid Reverb
The Hybrid Reverb Effect.
Hybrid Reverb combines two different approaches to reverberation in one device, blending
convolution reverb with a number of digital reverb algorithms. Using multiple routing options and
parameters, you can create unique reverb sounds, or use Hybrid Reverb to generate drone-like
soundscapes or completely transform any source material.
In addition to providing a selection of impulse responses, Hybrid Reverb allows you to import any
audio file to use as an impulse response (also known as an IR), greatly increasing your sound design
opportunities. Dedicated controls can be employed to shape any chosen impulse response.
The algorithmic engine contains several reverb modes, each providing a different set of parameters
and sonic properties, ranging from clean and creamy to metallic and gong-like.
The convolution and algorithmic engines can be used independently, or combined together in series
or parallel, with their volume relationship being continuously adjustable. An EQ section further shapes
the reverb’s sound and can be selectively applied to the two reverb engines. An additional control
introduces degradation of the signal, emulating the behavior of older digital reverb units.
28.23.1 Signal Flow
You can imagine signals being processed by Hybrid Reverb as flowing from the left side of the device
towards the right side, passing first through the input section, then into the reverb engines. The
relationship between the two reverb engines is affected by the routing section, after which the signal
passes through the EQ section, and then finally to the output.
The convolution reverb engine’s controls are yellow in color, while the algorithmic engine’s controls
are displayed in blue.
28.23.2 Input Section
Using the Send knob, you can choose the amount of gain applied to the signal that feeds the reverb.
Note that the dry signal is not affected and will still pass through the device.
Predelay controls the delay time before the onset of the first early reflection. This delays the
reverberation relative to the input signal. One’s impression of the size of a real room depends partly
on this delay; typical values for “natural” sounds range from 1ms to 25ms. You can choose either a
time-based or beat-synced predelay time using the Predelay Sync buttons.
Feedback sets the amount of the predelay’s output that is fed back to its input. Note that both time-
based and beat-based predelay times have independent feedback settings.
The main window of Hybrid Reverb has two tabs: Reverb and EQ. The Reverb tab contains all controls
related to both the convolution and algorithmic reverb engines. Starting with the Routing chooser in
the center, you’ll find four options:
Serial routes the output of the convolution engine into the algorithmic engine. While the
convolution reverb is always active in this mode, Blend controls the amount of convolution
reverb fed into the algorithmic reverb. A setting of 100/0 produces pure convolution reverb,
while 0/100 generates pure algorithmic reverb which has been fed by the convolution reverb’s
output.
Parallel uses both convolution and algorithmic reverb engines, but separates them from each
other. The Blend knob adjusts the level balance between the two different reverb engines, with
a setting of 100/0 generating pure convolution reverb and 0/100 producing pure algorithmic
reverb.
Algorithm uses only the algorithmic reverb engine.
Convolution uses only the convolution reverb engine.
Hybrid Reverb’s user interface changes dynamically, so that when a reverb engine is not in use, its
controls will appear grayed out.
The Blend knob blends between the output of the convolution and algorithm sections when Routing is
set to Serial or Parallel. Note that when either Algorithm or Convolution is selected in the Routing
chooser, the Blend knob will not have an effect.
28.23.3 Convolution Reverb Engine
Hybrid Reverb’s Convolution Reverb Section.
A convolution reverb uses recordings of actual spaces (called impulse responses) to create its effect.
This allows you to place your sounds in practically any space for which you have a recording. For a
more typical reverb sound, this can include some of the most famous halls and studios throughout the
world. With a more creative approach, you can use recordings of anything, from snare drums to
garbage cans, or even instrumental and vocal recordings!
Impulse responses can be chosen in the Convolution IR menu. The upper drop-down menu chooses
the category of impulse response, while the lower drop-down menu chooses a specific impulse
response from within that category. Backward and forward arrow buttons are provided for easy
browsing through impulse responses. These arrow buttons will automatically switch to the next
category when you reach the end of the current one, so you can continuously move through the
impulse responses using the arrows alone. The chosen impulse response’s waveform is then shown in
the main display, which changes based on the Attack, Decay, and Size settings (described below).
The various impulse response categories are: Early Reflections, Real Places, Chambers and Large
Rooms, Made for Drums, Halls, Plates, Springs, Bigger Spaces, Textures, and User.
To add your own impulse responses to the User category, drag and drop the IR audio file into Hybrid
Reverb’s convolution waveform display. If you add a file from a folder that contains other audio files,
all files will be added as impulse responses. Note: if you remove Hybrid Reverb from a track and add
it again, the previously added User samples will no longer be available in the User category.
However, you can drag and drop the samples into the waveform display again to repopulate the list.
The Attack, Decay, and Size parameters control the impulse response’s amplitude envelope. The
Attack parameter controls the attack time of the envelope, while the Decay parameter controls the
decay time of the envelope. The Size parameter adjusts the relative size of the impulse response.
28.23.4 Algorithmic Reverb Engine
Hybrid Reverb’s Algorithmic Reverb Section.
In comparison to the convolution engine, the algorithmic engine is based purely on digital delay lines,
and no samples are used.
To the right of the Blend knob you will find the controls for the algorithmic reverb engine. Different
parameters will be displayed depending on what you choose in the Algorithm chooser.
Five different algorithms are available: Dark Hall, Quartz, Shimmer, Tides and Prism. For all
algorithms, the Decay, Size, Delay and Freeze parameters are available.
Decay adjusts the approximate time required for the algorithm’s reverb tail to drop to 1/1000th (-60
