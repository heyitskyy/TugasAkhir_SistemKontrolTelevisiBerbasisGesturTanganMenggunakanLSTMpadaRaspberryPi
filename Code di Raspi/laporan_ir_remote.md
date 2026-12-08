# 📟 Laporan IR Transmitter, Receiver & Kode Remote

> Dibuat: 20 November 2026
> Sumber: hasil inspeksi sistem Raspberry Pi & project `/home/kyy/TA/`

---

## 🔌 GPIO IR Transmitter & Receiver

Berdasarkan konfigurasi overlay di `/boot/firmware/config.txt` (baris 58–59) dan device tree:

| Perangkat | GPIO | Pin Fisik | Device LIRC | Driver Kernel |
|---|---|---|---|---|
| **IR Transmitter** (gpio-ir-tx) | **GPIO 17** | Pin 11 | `/dev/lirc0` | `gpio-ir-tx` |
| **IR Receiver** (gpio-ir) | **GPIO 18** | Pin 12 | `/dev/lirc1` | `gpio_ir_recv` |

Konfigurasi overlay di `/boot/firmware/config.txt`:

```txt
dtoverlay=gpio-ir,gpio_pin=18      # receiver
dtoverlay=gpio-ir-tx,gpio_pin=17   # transmitter
```

Kode di `/home/kyy/TA/testdata.py` sudah konsisten dengan konfigurasi ini:

```python
IR_TRANSMIT_DEVICE = os.environ.get("IR_TRANSMIT_DEVICE", "/dev/lirc0")   # TX GPIO 17
IR_RECEIVER_DEVICE = os.environ.get("IR_RECEIVER_DEVICE", "/dev/lirc1")   # RX GPIO 18
```

---

## 📡 Kode Remote Hasil Capture

Hasil capture tersimpan di `/home/kyy/TA/result/ir_codes/`, dipetakan lewat
`/home/kyy/TA/result/ir_actions.json`:

```json
{
  "volume_up": "result/ir_codes/volume_up.ir",
  "volume_down": "result/ir_codes/volume_down.ir",
  "channel_up": "result/ir_codes/channel_up.ir",
  "channel_down": "result/ir_codes/channel_down.ir"
}
```

### Protokol

Semua tombol menggunakan **protokol NEC**:

- Header: `+9000µs / -4500µs`
- Bit `0`: ≈ `560µs / 560µs`
- Bit `1`: ≈ `560µs / 1690µs`
- Semua tombol memiliki **address yang sama**, dan checksum inverse-nya valid
  (`addr ^ addr_inv = 0xFF`, `cmd ^ cmd_inv = 0xFF`).

### Hasil Decode

NEC mengirim data **LSB-first**, jadi representasi konvensionalnya:

| Aksi | Address (NEC) | Command (NEC) | File Capture |
|---|---|---|---|
| **Volume Up** | `0x04` | `0x02` | `volume_up.ir` |
| **Volume Down** | `0x04` | `0x03` | `volume_down.ir` |
| **Channel Up** | `0x04` | `0x06` | `channel_up.ir` |
| **Channel Down** | `0x04` | `0x07` | `channel_down.ir` |

> Jika dibaca langsung dari urutan bit mentah (MSB-first), address terbaca `0x20`
> dan command `0x40`, `0xC0`, `0x60`, `0xE0` — ini adalah bit-reverse dari nilai
> konvensional di atas.

---

## 🚀 Cara Mengirim Ulang Kode IR

File `.ir` berisi timing mentah (raw pulse-space), yang andal diputar ulang
melalui `ir-ctl --send`:

```bash
# Contoh: kirim Volume Up
ir-ctl -d /dev/lirc0 --send /home/kyy/TA/result/ir_codes/volume_up.ir
```

Merekam ulang tombol remote:

```bash
ir-ctl -d /dev/lirc1 --receive --one-shot /home/kyy/TA/result/ir_codes/<nama_tombol>.ir
```

Pemetaan gestur → aksi IR di project (dari `testdata.py`):

| Gestur | Aksi IR |
|---|---|
| `swipe_right` | `channel_up` |
| `swipe_left` | `channel_down` |
| `rotate_right` | `volume_up` |
| `rotate_left` | `volume_down` |
| `no_gesture` | *(tidak ada)* |
