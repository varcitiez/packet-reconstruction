# packet-reconstruction

This project transmits network packets each holding numerical values, a sequence number, and a timestamp. Leveraging numerical methods I will then estimate the numerical data contained in missing or delayed packets. The application will consist of a sender and a receiver communicating over a Python UDP socket, and the program will maintain a user-inputted packet transfer rate. If the receiver does not receive a packet in the expected time
frame, it will use a method to predict what the packet should have been to maintain a continuous stream of data at the packet transfer rate. The methods I will investigate using are as follows:

(1) Linear approximation using the line of best fit of the last n received
measurements verses timestamp, then extrapolate to the missing
measurement’s time.

(2) Linear interpolation using the packets acquired before and after the
dropped/late packet

(3) Duplicating the last packet

I will then perform an analysis of which method results in more accurate results compared to the full set of data.

The tests will occur using two separate devices over a network and with a function that simulates lag at the sender end by dropping or delaying transmissions to observe behavior expects to process virtually continuous data, that is, parsing the position of a mouse or an ECG graph are viable use-cases.
