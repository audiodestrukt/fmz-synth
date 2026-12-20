# FMZ pin map (AC7916A, QFN-76)

Pins marked **FM-1** are on the same pin as the M-VAVE FM-1 (AC7911B8), so its drivers recompile unchanged.

| Function | Pin(s) | Notes |
|---|---|---|
| Key matrix rows 0..5 | PA0, PA5, PA6, PA7, PA8, PB7 | **FM-1**. Internal pull-ups, low = closed |
| Column shift registers | PA4 data, PA3 clock, PA1 latch | **FM-1**. 2 x 74HC595; scan word bit n = column n, low = selected |
| MASTER pot | PB6 (ADC4) | **FM-1** |
| Screen SPI1 | PC9 clock, PC10 data, PC7 CS, PC8 D/C | **FM-1** |
| Screen reset | PC6 | new |
| Screen backlight | PA2, low = on | **FM-1** polarity, through a P-FET |
| MIDI in | PH8 (UART1 RX) | **FM-1**. H11L1 optocoupler, TRS type A |
| MIDI out | PH2 (UART2 TX) | new. TRS type A, 3.3 V |
| Audio out | DACL, DACR | chip's own DAC, line level (10 uF + 100 R) |
| Audio in | PH7 (AUX1) left, PH4 (AUX3) right | 1 k + 1 uF each |
| USB device / power | FUSBDP, FUSBDM | USB-C. Also JieLi's download port |
| USB host | HUSBDP, HUSBDM | USB-A, high-speed controller, 0.5 A fuse |
| Boot flash | PD0 CS, PD1 D1, PD2 D2, PD3 D3, PD4 CLK, PD5 D0, PD6 power | W25Q128, quad-capable |
| Reset button | PB1 | hold 8 s |
| Expansion header | PH0, PH1, PC0..PC5, PA9, PA10, PH3, PH5, PH6, PH9, PB2, PB3 | plus 3V3, 5V, 2 x GND. I2C on PH0/PH1, I2S/parallel-LCD pins on PC0..PC5 |
| Unused | PA10/PA9 LEDs of the FM-1 | on the header instead; no button LEDs in v1 |

Matrix positions (row, column) for every key, button and encoder phase are the FM-1's `FM1_KEYMAP` and
`FM1_ENC` tables, copied into `pcb/lib/layout.ts`.
