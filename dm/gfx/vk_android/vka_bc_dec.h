// SPDX-License-Identifier: MIT
// BCn texture CPU decoding bridge for Mali staging
#ifndef VKA_BC_DEC_H
#define VKA_BC_DEC_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

// Returns 1 if nvn_format is a BC format supported for CPU decompression (BC1..BC5, BC7)
int vka_bc_is_bcn(int nvn_format);

// Returns 1 if the format is sRGB
int vka_bc_is_srgb(int nvn_format);

// Decodes a linear block-compressed image into dst (which must be at least width * height * 4 bytes RGBA8).
// Returns 0 on success, non-zero on error.
int vka_bc_decode(int nvn_format, const uint8_t *src, uint8_t *dst, uint32_t width, uint32_t height);

#ifdef __cplusplus
}
#endif

#endif // VKA_BC_DEC_H
