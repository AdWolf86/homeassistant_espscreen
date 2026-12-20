# Elecrow CrowPanel Advance 7 ESP32-S3, experimental

Added for [website wish 302](https://tessera-maxgramser.on-forge.com/wishlist/302).
This is the **CrowPanel Advance 7 ESP32-S3**, model DIS02170A: a 7-inch 800 x 480 IPS panel over RGB, GT911
capacitive touch, an ESP32-S3 with 16 MB flash and 8 MB octal PSRAM.

**VERIFY BEFORE FLASHING: this profile is only for PCB V1.3, V1.4 and V1.5. PCB V1.0 and V1.2 are unsupported
because their backlight/reset protocol differs.** Check the revision printed on the PCB. Physical acceptance by the
project has not been performed.

## Install

Update Tessera Screen Manager and choose **CrowPanel · 7 inch** (Advance 7 ESP32-S3, marked Experimental) in
**New screen**. Follow [Easy setup](EASY_SETUP.md) to create a profile with its own name, Wi-Fi references and unique
API/OTA keys. Choose the correct USB port, or download the firmware to flash with ESPHome Web from your own computer.
Keep an existing working profile if the board is already installed.

The remote package is `packages/crowpanel7.yaml`; the checkout entry is `checkout/crowpanel7.yaml`. Both combine
`packages/core.yaml` with `packages/boards/crowpanel7.yaml`. The USB serial connection uses a WCH USB-to-UART bridge,
and the logger uses UART0.

## Layout and capabilities

- Landscape: 800 x 480, four columns of four cells. Portrait: 480 x 800, two columns of seven cells.
- The standard look at 133 dpi, so a tile keeps its size in millimetres.
- Up to 128 tiles on 24 pages and twelve items in a page's top bar, within the screen's measured memory budget.
- The backlight takes levels. The V1.3+ protocol sends one byte to the STC8H1K28 at I2C address 0x30: 245 switches
  the backlight off, 0 is full brightness and 244 is the dimmest visible level. Brightness, standby and night mode use
  the shared implementation and still need physical verification on this board.
- The BOOT key on GPIO0 is the standby key. Wake behavior still needs physical verification.
- Camera tiles, full-screen camera images and camera alerts show Home Assistant pictures through the shared PSRAM
  implementation. Their operation on this board still needs physical verification.
- GT911 reports pixel coordinates at address 0x5D, with no resistive calibration. The touch panel is polled without
  declaring an interrupt or reset pin.
- LVGL uses a 12 % draw buffer, as the other 800 x 480 boards do.

## Optional voice assistant

The profile declares the speaker, PDM microphone and amplifier only. The assistant itself stays an opt-in: install the
**Voice assistant** plugin from Tessera's Plugins page when you want it. That plugin supplies `voice_assistant` and
`micro_wake_word`, with on-device wake detection and the shared audio owner's priority rules. Other boards get no
assistant package or voice UI.

For a compact indicator, put the plugin's **busy** item in the page's top bar. A microphone means listening, dots mean
processing, a speaker means replying, and a red confused robot means an error. The larger conversation popup is a
separate plugin choice and can be turned off in its settings. Do not run a second assistant beside the plugin.

The audio defaults are deliberately conservative for an ESP32-S3 driving an RGB panel and LVGL:

- Speaker I2S: data GPIO4, BCLK GPIO5 and LRCLK GPIO6, at 16 kHz. The NS4168 has no volume register, so volume is
  software-controlled. There is no half-duplex switching and no playback-reference echo cancellation.
- PDM microphone: data GPIO20 and word clock GPIO19. No BCLK, GPIO2 or older revision's I2S settings are needed.
- The amplifier sits behind the STC8H1K28 at 0x30, not on an ESP32 GPIO. Command 248 enables it and 249 disables it;
  it is off in silence and follows playback. These commands, microphone gain, noise level and speaker level still need
  listening tests on the actual PCB.

**Set the function selector to MIC & SPK (S1=0, S0=0).** The speaker and SD card are exclusive on GPIO4/5/6. TF Card
mode disconnects the speaker, and the wireless-module slot also conflicts with these audio pins and microphone
GPIO19/20. This profile includes no SD-card support. The PDM microphone may work in TF Card mode on some revisions,
but that is not a supported voice configuration here. Do not enable both an SD package and the audio package.

Before relying on voice, test wake detection during page turns, dragging and camera use, all four indicator states,
startup silence, amplifier enable and disable, and short replies. Check for pops, clipping, missed wake words and LVGL
or Wi-Fi stalls. Physical acceptance has not been performed.

## Hardware references

- [ESPHome's CROWPANEL-ADVANCE-7 model](https://github.com/esphome/esphome/blob/2026.11.1/esphome/components/mipi_rgb/models/elecrow.py)
  supplies the panel timings, RGB order and pin map: DE GPIO42, HSYNC GPIO40, VSYNC GPIO41, PCLK GPIO39;
  red GPIO7, GPIO17, GPIO18, GPIO3 and GPIO46; green GPIO9, GPIO10, GPIO11, GPIO12, GPIO13 and GPIO14;
  blue GPIO21, GPIO47, GPIO48, GPIO45 and GPIO38.
- The model's default pixel clock is 20 MHz. This profile uses 16 MHz, the setting reported as stable by a board owner.
  A 12 MHz clock was reported to leave a blank grey picture.
- I2C uses SDA GPIO15 and SCL GPIO16 at 400 kHz. The GT911 is at 0x5D and the STC8H1K28 is at 0x30 on the same bus.
- [Elecrow's board wiki](https://www.elecrow.com/wiki/ESP32_Display-7.0_inch%28Advance_Series%29wiki.html) documents
  the V1.3 backlight range and says that V1.4 keeps its hardware and I/O pins, while V1.5 changes only the silkscreen.
  It also documents the different V1.0 and V1.2 backlight control, which this profile does not implement.

## What to report while testing

1. The PCB revision, successful boot and appearance in Tessera.
2. Correct colours and a stable picture across several page changes and cold starts. Report flicker, a sideways shift
   or Wi-Fi trouble, together with the pixel clock if you changed it.
3. Physical taps near each corner, slider drags and edge swipes, lying down and standing up.
4. Brightness across its range, including full brightness, the dimmest visible level and off. Test standby, waking by
   touch, the BOOT key and night mode several times in a row.
5. A full page of tiles, opening and closing the settings and detail cards.
6. Camera tile pictures, full-screen camera images and camera alerts, including repeated opens and closes.
7. With MIC & SPK selected and the Voice assistant plugin installed, wake detection and all four indicator states,
   amplifier enable and disable, startup silence, short sounds and a complete reply. Confirm that no SD or wireless
   module is trying to use the same pins.
8. Free internal heap with a full layout (the Heap Free sensor under Diagnostic), any reset or I2C errors, and how
   long the screen stayed running.

Do not publish Wi-Fi passwords or API/OTA keys with logs.
