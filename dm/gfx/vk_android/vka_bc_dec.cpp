// SPDX-License-Identifier: MIT
// BCn texture CPU decoding bridge for Mali staging
#include "vka_bc_dec.h"
#include "bc_decoder.h"
#include <vector>
#include <cstddef>
#include <cstdint>

extern "C" int vka_bc_is_bcn(int nvn_format) {
    switch (nvn_format) {
    case 0x41: case 0x42: case 0x45: case 0x46: // BC1
    case 0x43: case 0x47:                         // BC2
    case 0x44: case 0x48:                         // BC3
    case 0x49: case 0x4A:                         // BC4
    case 0x4B: case 0x4C:                         // BC5
    case 0x4D: case 0x4E:                         // BC7
        return 1;
    default:
        return 0;
    }
}

extern "C" int vka_bc_is_srgb(int nvn_format) {
    switch (nvn_format) {
    case 0x45: case 0x46: // BC1 sRGB
    case 0x47:             // BC2 sRGB
    case 0x48:             // BC3 sRGB
    case 0x4E:             // BC7 sRGB
        return 1;
    default:
        return 0;
    }
}

extern "C" int vka_bc_decode(int nvn_format, const uint8_t *src, uint8_t *dst, uint32_t width, uint32_t height) {
    if (!vka_bc_is_bcn(nvn_format) || !src || !dst || width == 0 || height == 0) return -1;

    const uint32_t grid_w = (width + 3) / 4;
    const uint32_t grid_h = (height + 3) / 4;
    const uint64_t pixels = (uint64_t)width * height;

    uint32_t block_bytes = 16;
    bool is_bc1 = false, is_bc2 = false, is_bc3 = false, is_bc4 = false, is_bc5 = false, is_bc7 = false;
    bool is_signed = false;

    switch (nvn_format) {
    case 0x41: case 0x42: case 0x45: case 0x46:
        is_bc1 = true; block_bytes = 8; break;
    case 0x43: case 0x47:
        is_bc2 = true; block_bytes = 16; break;
    case 0x44: case 0x48:
        is_bc3 = true; block_bytes = 16; break;
    case 0x49:
        is_bc4 = true; block_bytes = 8; is_signed = false; break;
    case 0x4A:
        is_bc4 = true; block_bytes = 8; is_signed = true; break;
    case 0x4B:
        is_bc5 = true; block_bytes = 16; is_signed = false; break;
    case 0x4C:
        is_bc5 = true; block_bytes = 16; is_signed = true; break;
    case 0x4D: case 0x4E:
        is_bc7 = true; block_bytes = 16; break;
    default:
        return -1;
    }

    if (is_bc4) {
        std::vector<uint8_t> narrow(pixels, 0);
        for (uint32_t by = 0; by < grid_h; ++by) {
            for (uint32_t bx = 0; bx < grid_w; ++bx) {
                const uint8_t *block_src = src + (uint64_t{by} * grid_w + bx) * block_bytes;
                const uint32_t px = bx * 4;
                const uint32_t py = by * 4;
                uint8_t *block_dst = narrow.data() + (uint64_t{py} * width + px);
                bcn::DecodeBc4(block_src, block_dst, px, py, width, height, is_signed);
            }
        }
        for (uint64_t i = 0; i < pixels; ++i) {
            dst[i * 4 + 0] = narrow[i];
            dst[i * 4 + 1] = 0;
            dst[i * 4 + 2] = 0;
            dst[i * 4 + 3] = 255;
        }
    } else if (is_bc5) {
        std::vector<uint8_t> narrow(pixels * 2, 0);
        for (uint32_t by = 0; by < grid_h; ++by) {
            for (uint32_t bx = 0; bx < grid_w; ++bx) {
                const uint8_t *block_src = src + (uint64_t{by} * grid_w + bx) * block_bytes;
                const uint32_t px = bx * 4;
                const uint32_t py = by * 4;
                uint8_t *block_dst = narrow.data() + (uint64_t{py} * width + px) * 2;
                bcn::DecodeBc5(block_src, block_dst, px, py, width, height, is_signed);
            }
        }
        for (uint64_t i = 0; i < pixels; ++i) {
            dst[i * 4 + 0] = narrow[i * 2 + 0];
            dst[i * 4 + 1] = narrow[i * 2 + 1];
            dst[i * 4 + 2] = 0;
            dst[i * 4 + 3] = 255;
        }
    } else {
        for (uint32_t by = 0; by < grid_h; ++by) {
            for (uint32_t bx = 0; bx < grid_w; ++bx) {
                const uint8_t *block_src = src + (uint64_t{by} * grid_w + bx) * block_bytes;
                const uint32_t px = bx * 4;
                const uint32_t py = by * 4;
                uint8_t *block_dst = dst + (uint64_t{py} * width + px) * 4;
                if (is_bc1) {
                    bcn::DecodeBc1(block_src, block_dst, px, py, width, height);
                } else if (is_bc2) {
                    bcn::DecodeBc2(block_src, block_dst, px, py, width, height);
                } else if (is_bc3) {
                    bcn::DecodeBc3(block_src, block_dst, px, py, width, height);
                } else if (is_bc7) {
                    bcn::DecodeBc7(block_src, block_dst, px, py, width, height);
                }
            }
        }
    }
    return 0;
}
