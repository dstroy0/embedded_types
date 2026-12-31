/* embedded_types - Copyright (C) 2026 Douglas Quigg (dstroy0) <dquigg123@gmail.com>
 * SPDX-License-Identifier: AGPL-3.0-or-later WITH AdditionRef-Game-exception OR LicenseRef-Commercial OR LicenseRef-Educational
 *
 * Every use falls under AGPL-3.0-or-later unless you hold explicit permission, which is either a
 * negotiated commercial licensing contract or an educator's license issued to you personally.
 */
/**
 * @file weak_call_read.c
 * @brief A weak default function and its caller in one unit, for test_embed_compiler_directives.c.
 *
 * weak_call_strong.c replaces the default. That unit compiles without -flto, as its CMakeLists.txt sets, and this
 * unit compiles with the -flto of the suite. There GCC can put the body of the default into the caller.
 * @author dstroy0 (Douglas Quigg) <dquigg123@gmail.com>
 * @date 2026-12-30
 */
#include "embed_compiler_directives.h"
#include <stdint.h>

/**
 * @brief The function that weak_call_strong.c replaces.
 *
 * @return 3, the value of the default.
 */
uint32_t weak_call_replaced(void);

EMBED_WEAK_DEFAULT(weak_call_replaced)
EMBED_WEAK uint32_t EMBED_WEAK_NAME(weak_call_replaced)(void);

EMBED_WEAK uint32_t EMBED_WEAK_NAME(weak_call_replaced)(void)
{
    return 3u;
}

/**
 * @brief Calls weak_call_replaced from the unit of its default.
 *
 * @return The value of the definition that the link takes.
 */
uint32_t weak_call_replaced_read(void);

uint32_t weak_call_replaced_read(void)
{
    return weak_call_replaced();
}
