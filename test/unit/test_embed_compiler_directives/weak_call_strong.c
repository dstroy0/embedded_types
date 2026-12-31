/* embedded_types - Copyright (C) 2026 Douglas Quigg (dstroy0) <dquigg123@gmail.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later WITH AdditionRef-Game-exception OR LicenseRef-Commercial OR LicenseRef-Educational
 *
 * Every use falls under AGPL-3.0-or-later unless you hold explicit permission, which is either a
 * negotiated commercial licensing contract or an educator's license issued to you personally.
 */
/**
 * @file weak_call_strong.c
 * @brief The strong definition that replaces the weak default of weak_call_read.c.
 *
 * This unit compiles without -flto, as its CMakeLists.txt sets, as the host pass of nvcc does.
 * @author dstroy0 (Douglas Quigg) <dquigg123@gmail.com>
 * @date 2026-12-30
 */
#include <stdint.h>

/**
 * @brief The definition that replaces the weak default.
 *
 * @return 11, the value that a call through the default unit must reach.
 */
uint32_t weak_call_replaced(void);

uint32_t weak_call_replaced(void)
{
    return 11u;
}
