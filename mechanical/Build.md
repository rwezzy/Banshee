# Banshee adjustable bench frame

The upright carries one ELP stereo camera, four AITRIP INMP441 microphone breakouts and two ACEIRMC VL53L5CX range breakouts. Two electronics boards ride lengthwise on the base. All fasteners, feet and wedges print with the frame. Only the electronics, connector pins and cables are additional.

![Front and deck positions](placement.png)

## Assembly

1. Print the main plate in millimetres at 100%, in the orientation supplied. Four short plastic feet have horizontal grooves. Slide the grooves onto the front and rear perimeter rails of the flat deck, two feet per rail. The thicker jaw sits underneath and provides clearance for the nuts. Slide the upright's bottom rail into the two sockets near the front of the deck. Push one tapered key, thin end down, into each socket behind the upright.
2. Mount the ELP board horizontally in the middle. Use four of the **short** offset-head screws, through the four slots with nuts behind the face. Slide each shaft outside the board outline, then turn the projecting tip of its head over a bare board edge. Hold the head and tighten the rear nut with your fingers. The camera arrives with both lenses already attached. Leave each lens barrel free. Give the camera cable a loose loop out to the side before taking it behind the frame.
3. Mount a microphone at each of the four outer stations and a time-of-flight board at each of the two inner upper stations. Use two short screws per station. Slide shafts close to opposite board edges, turn both heads inward, and tighten just enough to stop rotation. Orient the sound inlet or dark optical window toward the scene. The center openings provide clearance. Rotate a breakout so its wired header exits to the side. Clamp bare PCB edges; choose another orientation if a clamp contacts a surface component. The slots allow screw centers roughly 15–28 mm apart on these stations, and their heads reach inward. Fit depends on available bare edges. Leave the extra microphone as a spare.
4. Put the Tang Nano on the left pair of raised saddles and ESP32-S3 on the right, viewed from behind. The two narrow supports under the center of each board leave 6 mm above the deck under the outer pin rows. Use four **long** screws per board, with the heads over exposed side edges and nuts underneath the deck. Plug USB and header cables in loosely before choosing the final positions. USB ends face the open rear. The frame has no lid or rear wall, so elbows, tall components and cable plugs extend into open air. Finger-test each board and the two upright joints for movement.
5. The optional breadboard STL contains a separate bench cradle with four long screws, nuts and feet. Center the breadboard lengthwise across the two slotted crossbars. Clip the feet to the side rails. Move the screw shafts against the sides and turn the heads over the plastic margins. Half- and full-length boards can overhang; the slotted rails target roughly 30–63 mm wide breadboards with an accessible lip. Keep it alongside the frame so the jumper wires reach without tension.

## Wiring space

The four mics need power, a common ground, shared timing wires, a left/right selection connection on each module and two data returns (one from each pair). Route their short jumper leads behind the face through the triangular openings. Keep the four channel labels consistent when you plug them into the Tang Nano. Both range sensors need power, ground and the two shared control-bus wires; reserve separate enable leads for starting them at distinct addresses. The Tang Nano and ESP32-S3 also need a data link and common ground for the proposed capture design. The ESP32-S3 native USB and ELP USB connect separately to the host. Leave the Tang programming port reachable. Use the breakout pinouts and firmware assignments for electrical connections. This frame supplies the mechanical mounts.

Plug the wires in before fully tightening. Route connector housings around the open edges where underside pins are longer than the printed clearance. Avoid dangling wires across the camera lenses, ranging windows or microphone inlets. The larger USB cable jackets can rest on the desk behind the frame. Support a heavy cable on the desk before it reaches the camera so its weight cannot twist the board.

## Dimensions and setup

The camera band uses ELP's published 80 × 16.5 mm board outline. The controller saddles use the Tang Nano's 70 × 26 mm outline and Espressif's 62.74 × 25.4 mm reference outline as starting points. Exact connector heights and component placements on the delivered third-party boards remain unverified. In the front view, microphone target centers are 94 mm apart horizontally and 60 mm vertically. In a new mount calibration, account for the actual location of each sound inlet. Use [the Banshee geometry profile](../hardware/bench.json) when predicting a delay. The printed frame was reused from the earlier DIY design. The board drawing for the HiLetgo N16R8 variant lists 57 × 28 mm, so inspect accessible clamp edges and cable clearance on that board before tightening. The original SoundScope carrier_v3 profile described a different ring and camera.

[ELP camera](https://www.elpcctv.com/elp-13mp-960p-usb20-dual-lens-usb-camera-module-synchronized-stereo-camera-for-3d-depth-detection-p-126.html) · [Sipeed drawing](https://dl.sipeed.com/TANG/Nano%209K/1_Specification/Sipeed_Tang_nano_9K_Datasheet_ENV1.0.pdf) · [Espressif reference](https://dl.espressif.com/dl/DXF_ESP32-S3-DevKitC-1_V1_20210312CB.pdf)

## Print order

For the main build, print **main-plate.stl once**. It includes the upright, deck, sixteen short screws, eight long screws, twenty-four matching nuts, four feet and two upright wedges. For a smaller print bed, print face.stl, deck.stl and hardware.stl once each instead. Select the supplied orientation, millimetres and 100% scale. A 220 × 220 mm print bed accommodates the combined plate.

The optional **fit-check.stl** is one sensor station with two short screws and nuts. It sliced at about 11 minutes. Use it to check the threads, breakout edges, headers and microphones before a longer print. **optional-breadboard.stl** adds approximately 44 minutes when printed separately. It comes with its own hardware.

## Time on the reference profile

CuraEngine 4.13 estimated **2 h 55 min** for main-plate.stl. The layout occupies 205.1 × 205.5 mm. Reference settings were a 0.4 mm nozzle/line width, 0.28 mm layers, 0.24 mm first layer, two walls, three top and three bottom layers, grid infill spaced 3 mm, supports off and no brim. Speeds in mm/s were 55 outer walls, 75 inner walls and top/bottom, 80 infill, 25 first layer, and 120 travel. Combing was enabled throughout and avoiding other printed parts during travel was off. A slower profile took 3 h 19 min. These are simulated motion times; include printer heating and use the slicer's estimate for your own machine. Physical fit and slip under cable load are untested.
