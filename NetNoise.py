from scapy.all import *
from audiolazy import str2midi, midi2str
from midiutil import MIDIFile
import random

numOfPackets=500
packets = []
packetTTL = []
packetLen = []
packetProto = []
# these are the notes available to the midi mapping function
note_names = ['C0', 'C#0', 'D0', 'D#0', 'E0', 'F0', 'F#0', 'G0', 'G#0', 'A0', 'A#0', 'B0',
              'C1', 'C#1', 'D1', 'D#1', 'E1', 'F1', 'F#1', 'G1', 'G#1', 'A1', 'A#1', 'B1',
              'C2', 'C#2', 'D2', 'D#2', 'E2', 'F2', 'F#2', 'G2', 'G#2', 'A2', 'A#2', 'B2',
              'C3', 'C#3', 'D3', 'D#3', 'E3', 'F3', 'F#3', 'G3', 'G#3', 'A3', 'A#3', 'B3',
              ]

#maps value (or array of values) from one range to another
def map_value(value, min_value, max_value, min_result, max_result):
 result = min_result + (value - min_value)/(max_value - min_value)*(max_result - min_result)
 return result

# take a packet capture, and append packet data to variables to be used later.

pcap = rdpcap("netnoise_capture_1_udp-discord.pcapng")
for packet in pcap:
    try:
        packets.append(packet)
        packetTTL.append(packet.ttl)
        packetLen.append(packet.len)
        packetProto.append(packet.proto)
    except:
        pass

#BPM
bpm = 300  #beats per minute, if bpm = 60, 1 beat = 1 sec 

#MAP NOTES
note_midis = [str2midi(n) for n in note_names] 
n_notes = len(note_midis)
y_data = []
for i in range(len(packetLen)):
    y_data.append(map_value(packetLen[i], min(packetLen), max(packetLen), 0, 1))

midi_data = []
for i in range(len(y_data)):
    note_index = round(map_value(y_data[i], 0, 1, n_notes-1, 0)) 
    midi_data.append(note_midis[note_index])

#VELOCITY
vel_data = []
for i in range(len(packetLen)):
    note_velocity = random.randint(35,100)
    vel_data.append(note_velocity)

#create midi file object, add tempo
my_midi_file = MIDIFile(1) #MIDIFile(1) = one track 
my_midi_file.addTempo(track=0, time=0, tempo=bpm) 


print(midi_data) #sanity check to make sure it processed the data correctly
print(vel_data)  #sanity check to make sure it processed the data correctly

noteinterval = 0.25
#add midi notes to midi file object
for i in range(len(midi_data)):
    my_midi_file.addNote(track=0, channel=0, time=(noteinterval), pitch=midi_data[i], volume=vel_data[i], duration=0.5)
    noteinterval = noteinterval + 0.25
    
#create and save the midi file itself
with open("C:\\Users\\Mori\\Desktop\\netnoise samples\\netnoise_pcap_1-udp-discord" + '.mid', "wb") as f:
    my_midi_file.writeFile(f)