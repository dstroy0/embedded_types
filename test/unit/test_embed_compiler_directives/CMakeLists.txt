# embedded_types - Copyright (C) 2026 Douglas Quigg (dstroy0) <dquigg123@gmail.com>
# SPDX-License-Identifier: AGPL-3.0-or-later WITH AdditionRef-Game-exception OR LicenseRef-Commercial OR LicenseRef-Educational

embedded_types_add_suite(test_embed_compiler_directives)
# A second unit holds two objects of EMBED_WEAK_ZERO, and the suite defines one of them. The unit compiles at -O2, where
# GCC folds a weak const default into a read that comes after it
target_sources(test_embed_compiler_directives PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}/weak_zero_read.c")
if(CMAKE_C_COMPILER_ID MATCHES "GNU|Clang")
    set_source_files_properties("${CMAKE_CURRENT_SOURCE_DIR}/weak_zero_read.c" PROPERTIES COMPILE_OPTIONS "-O2")
endif()
# A weak default function and its caller in one unit, and the strong definition in a unit without -flto, as the host
# pass of nvcc gives it. With -flto on the suite, GCC can put the body of the default into the caller
target_sources(test_embed_compiler_directives PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}/weak_call_read.c"
                                                      "${CMAKE_CURRENT_SOURCE_DIR}/weak_call_strong.c")
if(CMAKE_C_COMPILER_ID MATCHES "GNU|Clang")
    set_source_files_properties("${CMAKE_CURRENT_SOURCE_DIR}/weak_call_read.c" PROPERTIES COMPILE_OPTIONS "-O2")
    set_source_files_properties("${CMAKE_CURRENT_SOURCE_DIR}/weak_call_strong.c" PROPERTIES COMPILE_OPTIONS "-fno-lto")
endif()
