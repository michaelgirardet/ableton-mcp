# 3.14 The Mixer

3.14 The Mixer
Consider an audio clip playing in an audio track. The audio signal from the clip reaches the leftmost
device in the chain. This device processes (changes) the signal and feeds the result into the next
device, and so on. The number of devices per track is theoretically unlimited. In practice, the
computer’s processing power imposes a limit on the number of devices you can use at the same time,
a topic that deserves separate discussion. Note that the signal connections between audio devices
are always stereo, but the software’s inputs and outputs can be configured to be mono in the Audio
Settings.
When the signal has passed through the device chain, it ends up in Live’s mixer. As the Session and
Arrangement share the same set of tracks, they also share the mixer. The mixer can be shown in both
views for convenience.
The Live Mixer in the Arrangement View.
To optimize the screen layout, the individual mixer sections can be shown or hidden using the Mixer
Controls entries in the View menu or the options in the Mixer Config Menu in the bottom right corner
of Live’s window.
The Mixer Config Menu Options.
The mixer has controls for volume, pan position and sends, which determine how much of a track’s
output feeds the associated return track’s input. Return tracks only contain effects, and not clips. Via
their sends, all tracks can feed a part of their signal into a return track and share its effects.
The mixer also includes a crossfader, which can create smooth transitions between clips playing on
different tracks. Live’s crossfader works like a typical DJ mixer crossfader, with the exception that it
allows crossfading not just two but any number of tracks — including the returns.
The Crossfader and Track Crossfader Assign Buttons.
Consider a MIDI track playing a clip. The MIDI signal from the clip is fed into the track’s device chain.
There, it is first processed by any number of MIDI effects. A MIDI effect receives and delivers MIDI
signals. The last MIDI effect in the chain is followed by an instrument, which receives MIDI and outputs
audio. Following the instrument, there can be any number of audio effects — as in an audio track.
A MIDI Effect, an Instrument and Some Audio Effects in a MIDI Track.
If a MIDI track has no instrument (and no audio effects), then the track’s output is a plain MIDI signal,
which has to be sent somewhere else to be converted into audio. In this case, the track’s mix and send
controls disappear from the mixer.
The Mixer for a MIDI Track without an Instrument.
