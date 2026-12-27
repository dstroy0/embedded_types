<!-- tools/api_pages.py writes this page from include/embed_types.h. Edit the header, then run the tool. -->

# embed_types.h

Source: [`include/embed_types.h`](https://github.com/dstroy0/embedded_types/blob/main/include/embed_types.h)

The exact-width integers, the boolean, and the machine word and index types a consumer builds on.

> **Note:** This header defines each name one time. A consumer that wants its own vocabulary makes aliases of these names. Then two libraries in one build agree on what a word is.

> **Note:** Each type comes from a macro in `embed_compiler_directives`.h, and so this header includes no header of the C library. A part whose byte is not eight bits has no eight-bit type. To port to such a part, edit `embed_compiler_directives`.h.

## Types

### `embed_u8` { #embed_u8 }

```c
typedef EMBED_U8_TYPE embed_u8;
```

The eight-bit unsigned integer that every scan and copy walks.

> **Note:** The assertions below pin the width. On a part whose byte is not eight bits, the char is wider, and an assertion stops the build.

### `embed_u16` { #embed_u16 }

```c
typedef EMBED_U16_TYPE embed_u16;
```

The sixteen-bit unsigned integer, pinned by the assertion below.

### `embed_u32` { #embed_u32 }

```c
typedef EMBED_U32_TYPE embed_u32;
```

The thirty-two-bit unsigned integer, pinned by the assertion below.

### `embed_u64` { #embed_u64 }

```c
typedef EMBED_U64_TYPE embed_u64;
```

The sixty-four-bit unsigned integer, pinned by the assertion below.

### `embed_i8` { #embed_i8 }

```c
typedef EMBED_I8_TYPE embed_i8;
```

The eight-bit signed integer, pinned by the assertion below.

### `embed_i16` { #embed_i16 }

```c
typedef EMBED_I16_TYPE embed_i16;
```

The sixteen-bit signed integer, pinned by the assertion below.

### `embed_i32` { #embed_i32 }

```c
typedef EMBED_I32_TYPE embed_i32;
```

The thirty-two-bit signed integer, pinned by the assertion below.

### `embed_i64` { #embed_i64 }

```c
typedef EMBED_I64_TYPE embed_i64;
```

The sixty-four-bit signed integer, pinned by the assertion below.

### `embed_size` { #embed_size }

```c
typedef EMBED_SIZE_TYPE embed_size;
```

The unsigned integer of a size in bytes, the type that [`EMBED_SIZEOF`](embed_compiler_directives.md#EMBED_SIZEOF), [`EMBED_ALIGNOF`](embed_compiler_directives.md#EMBED_ALIGNOF) and [`EMBED_OFFSETOF`](embed_compiler_directives.md#EMBED_OFFSETOF) give.

> **Note:** This type has the width of the `size_t` of the target. A consumer writes it where it means a size of an object, and includes no header of the C library.

> **Note:** [`EMBED_SIZE_MAX`](embed_compiler_directives.md#EMBED_U8_TYPE) in `embed_compiler_directives`.h is the largest value of this type.

### `embed_bool` { #embed_bool }

```c
#ifdef __cplusplus
typedef bool embed_bool;
#else
typedef _Bool embed_bool;
#endif
```

The truth value.

> **Note:** C++ gets bool and C gets `_Bool`. Both are keywords, so this typedef needs no header.

> **Note:** This header does not include `<stdbool.h>`. Its bool macro collides with the bool that some embedded SDKs define for themselves.

> **Note:** Both types change any nonzero value to 1 on conversion. Then a value that crosses between a library and its caller compares equal on either side. A plain eight-bit alias retains the value that it gets, and two true values can differ.

### `embed_word` { #embed_word }

```c
typedef EMBED_CAT(embed_u, EMBED_WORD_BITS) embed_word;
```

The unsigned word that every lane operation runs in, [`EMBED_WORD_BITS`](#EMBED_WORD_BITS) wide: the exact-width type above whose name ends in that width.

> **Note:** A consumer reasons in this register. A lane mask, a zero test and a byte count all have this width, so a change to [`EMBED_WORD_BITS`](#EMBED_WORD_BITS) changes what one operation covers.

> **Note:** [`EMBED_CAT`](embed_compiler_directives.md#EMBED_CAT) pastes the width onto the stem of the name, so one line serves each width. A build that defines [`EMBED_WORD_BITS`](#EMBED_WORD_BITS) gives a plain decimal, as 32, and not 32u.

### `embed_iword` { #embed_iword }

```c
typedef EMBED_CAT(embed_i, EMBED_WORD_BITS) embed_iword;
```

The signed word, the same register as [`embed_word`](#embed_word).

> **Note:** This type holds a result that goes below zero. An unsigned word would wrap it. The assertion below holds this type to the size of [`embed_word`](#embed_word).

### `embed_index` { #embed_index }

```c
typedef EMBED_CAT(embed_u, EMBED_INDEX_BITS) embed_index;
```

The index type, [`EMBED_INDEX_BITS`](#EMBED_INDEX_BITS) wide, for every offset and length.

> **Note:** This type is not `size_t`. `size_t` is as wide as the target's pointer. Then one expression would be 32-bit index arithmetic on a device and 64-bit on the host that tests it. One source would then emit different code on the two.

> **Note:** [`EMBED_CAT`](embed_compiler_directives.md#EMBED_CAT) pastes the width onto the stem of the name, as for [`embed_word`](#embed_word).

### `embed_address` { #embed_address }

```c
typedef EMBED_ADDRESS_TYPE embed_address;
```

The unsigned integer that holds an address, as wide as the pointer of the target.

> **Note:** This type is not [`embed_word`](#embed_word). A build can define [`EMBED_WORD_BITS`](#EMBED_WORD_BITS) narrower than the pointer, and a word then cuts an address. This type has the width of the pointer in each build.

> **Note:** A consumer casts an address to this type to test its alignment, or to take the distance between two addresses.

> **Note:** This type is the `uintptr_t` of the target. [`EMBED_ADDRESS_MAX`](embed_compiler_directives.md#EMBED_U8_TYPE) in `embed_compiler_directives`.h is its largest value.

### `embed_raw_word` { #embed_raw_word }

```c
EMBED_RAW_TYPE(embed_word, embed_raw_word);
```

The word again, readable from an address that is not a multiple of its width.

> **Note:** [`EMBED_RAW`](embed_compiler_directives.md#EMBED_RAW) lowers the alignment to one and permits access through an alias. A load through this type has a defined result at any address only with both. A load through the plain [`embed_word`](#embed_word) at an unaligned address stays undefined.

> _**Warning:**_ Where either attribute is not available, this type is the plain word, and C leaves a read through it undefined. Nothing diagnoses that. The warnings on [`EMBED_ALIGN`](embed_compiler_directives.md#EMBED_ALIGN) and [`EMBED_ALIAS`](embed_compiler_directives.md#EMBED_ALIAS) in `embed_compiler_directives`.h cover the same failure.

### `embed_stored_u64` { #embed_stored_u64 }

```c
#if EMBED_TARGET == EMBED_TARGET_EMBEDDED
typedef struct
{
    embed_u32 lower; /**< Bits 0 to 31 of the count. */
    embed_u32 upper; /**< Bits 32 to 63 of the count. */
} embed_stored_u64;
#else
typedef embed_u64 embed_stored_u64;
#endif
```

The stored form of a 64-bit count: one [`embed_u64`](#embed_u64) on a host and on a device, and two [`embed_u32`](#embed_u32) halves on an embedded target.

> **Note:** A value is an [`embed_u64`](#embed_u64) in each arm, and [`embed_stored_u64_get`](#embed_stored_u64_get) and [`embed_stored_u64_set`](#embed_stored_u64_set) convert it. The stored form is the only difference between the arms.

> **Note:** On an embedded target the halves are the lower word and the upper word of the count. Each is one plain load or store, and the stored form takes the alignment of an [`embed_u32`](#embed_u32). A count that stays below `2^32` changes only its lower word.

- `lower`: Bits 0 to 31 of the count.
- `upper`: Bits 32 to 63 of the count.

### `EmbedStoredU64GetCfg` { #EmbedStoredU64GetCfg }

```c
typedef struct
{
    const embed_stored_u64 *const stored; /**< The stored form [BORROWS]. */
} EmbedStoredU64GetCfg;
```

The parameters of [`embed_stored_u64_get`](#embed_stored_u64_get).

- `stored`: The stored form \[BORROWS\].

### `EmbedStoredU64SetCfg` { #EmbedStoredU64SetCfg }

```c
typedef struct
{
    embed_stored_u64 *const stored; /**< The stored form [BORROWS]. */
    const embed_u64 count;          /**< The count. */
} EmbedStoredU64SetCfg;
```

The parameters of [`embed_stored_u64_set`](#embed_stored_u64_set).

- `stored`: The stored form \[BORROWS\].
- `count`: The count.

### `EmbedEnumProbe` { #EmbedEnumProbe }

```c
EMBED_ENUM_BYTE(EmbedEnumProbe, EMBED_ENUM_PROBE_MIN = 0, /**< Low end of the probe range. */
                EMBED_ENUM_PROBE_MAX = 255                /**< High end, the largest value eight bits hold. */
);
```

A one-byte enum used only to prove [`EMBED_ENUM_BYTE`](embed_compiler_directives.md#EMBED_ENUM_BYTE) gives one byte on this compiler.

> **Note:** Its range needs a single byte, so the assertion below fails only where the compiler accepted the packed attribute and disregarded it.

> _**Warning:**_ A failure means that every enum a consumer declares through [`EMBED_ENUM_BYTE`](embed_compiler_directives.md#EMBED_ENUM_BYTE) widens. Then any offset that comes from a struct with such an enum is wrong.

- `EMBED_ENUM_PROBE_MIN`: Low end of the probe range.
- `EMBED_ENUM_PROBE_MAX`: High end, the largest value eight bits hold.

### `EmbedStoredU64Ns` { #EmbedStoredU64Ns }

```c
typedef struct
{
    embed_u64 (*get)(const EmbedStoredU64GetCfg *args); /**< embed_stored_u64_get. */
    void (*set)(const EmbedStoredU64SetCfg *args);      /**< embed_stored_u64_set. */
} EmbedStoredU64Ns;
```

The dispatch table of `embed_types`.h: one member for each public function, in the order of the header.

> **Note:** [`EMBED_TABLE_LAYOUT`](embed_dispatch_layout.md#EMBED_TABLE_LAYOUT) asserts that the members sit at consecutive [`EMBED_FUNCTION_POINTER_BYTES`](embed_dispatch_layout.md#EMBED_FUNCTION_POINTER_BYTES) offsets.

- `args`: [`embed_stored_u64_get`](#embed_stored_u64_get).

## Macros

### `EMBED_TRUE` { #EMBED_TRUE }

```c
#define EMBED_TRUE ((embed_bool)1u)
```

True, cast to [`embed_bool`](#embed_bool).

> **Note:** The cast gives the macro [`embed_bool`](#embed_bool) type. A bare 1 would have type int, and [`EMBED_SIZEOF`](embed_compiler_directives.md#EMBED_SIZEOF) would measure it as int.

### `EMBED_FALSE` { #EMBED_FALSE }

```c
#define EMBED_FALSE ((embed_bool)0u)
```

False, cast to [`embed_bool`](#embed_bool).

> **Note:** The cast gives the macro [`embed_bool`](#embed_bool) type, for the reason given on [`EMBED_TRUE`](#EMBED_TRUE).

### `EMBED_WORD_BITS` { #EMBED_WORD_BITS }

```c
#ifndef EMBED_WORD_BITS
#if EMBED_ADDRESS_MAX == 0xFFFFFFFFFFFFFFFFu
#define EMBED_WORD_BITS 64
#elif EMBED_ADDRESS_MAX == 0xFFFFFFFFu
#define EMBED_WORD_BITS 32
#elif EMBED_ADDRESS_MAX == 0xFFFFu
#define EMBED_WORD_BITS 16
#endif
#endif
```

The width of the machine word in bits, derived from the target's pointer width.

> **Note:** [`EMBED_ADDRESS_MAX`](embed_compiler_directives.md#EMBED_U8_TYPE) comes from the compiler. The build supplies no width of its own here, and it cannot supply a wrong one.

> **Note:** A build whose register width differs from its pointer width defines this on the command line ahead of this header. The x32 and ILP32-on-64 ABIs are examples. A large-model eight-bit target is another: its pointer is wider than the register that indexes with it.

> _**Warning:**_ The `#error` arm below fires where [`EMBED_ADDRESS_MAX`](embed_compiler_directives.md#EMBED_U8_TYPE) is not 16, 32 or 64 bits wide. This header does not guess. A silent fall to the narrowest width would halve every lane on a machine that has more.

### `EMBED_WORD_BITS_WAS_OVERRIDDEN` { #EMBED_WORD_BITS_WAS_OVERRIDDEN }

```c
#ifndef EMBED_WORD_BITS
#define EMBED_WORD_BITS_WAS_OVERRIDDEN 0
#else
#define EMBED_WORD_BITS_WAS_OVERRIDDEN 1
#endif
```

Set to 0 where this header derives the word width, 1 where the build defines it.

> **Note:** This header sets the flag itself. Otherwise a build that overrides the width must set a second macro to match, and the two can drift apart.

> **Note:** A check that the word width matches the pointer width holds only where the derivation ran. A build that overrides the width declares that the two differ.

> **Note:** Both arms define this macro, so `#ifdef` [`EMBED_WORD_BITS_WAS_OVERRIDDEN`](#EMBED_WORD_BITS_WAS_OVERRIDDEN) is always true. Test it with `#if`.

Set to 1 where the build defined [`EMBED_WORD_BITS`](#EMBED_WORD_BITS) ahead of this header.

### `EMBED_INDEX_BITS` { #EMBED_INDEX_BITS }

```c
#ifndef EMBED_INDEX_BITS
#if EMBED_WORD_BITS == 16
#define EMBED_INDEX_BITS 16
#else
#define EMBED_INDEX_BITS 32
#endif
#endif
```

The width of an offset or a length in bits.

> **Note:** This width is separate from the word width, because an offset does not need the full width of the register. A 64-bit host with 32-bit offsets halves the cost of a descriptor.

> **Note:** The default is the word width at 16 bits and 32 above it. That gives 16 on a 16-bit word, 32 on a 32-bit word, and 32 on a 64-bit word, so the index fits the register in all three.

> _**Warning:**_ A build that wants 16-bit offsets on a wider register defines this ahead of this header. The assertion below stops an override wider than the word.

## Functions

### `embed_stored_u64_get` { #embed_stored_u64_get }

```c
EMBED_HOST_DEVICE EMBED_INLINE embed_u64 embed_stored_u64_get(const EmbedStoredU64GetCfg *args);
```

The count that a stored form holds.

- `[in]`: args The parameters, as EmbedStoredU64GetCfg holds them \[BORROWS\].

\*\*Returns:\*\* The count.

### `embed_stored_u64_set` { #embed_stored_u64_set }

```c
EMBED_HOST_DEVICE EMBED_INLINE void embed_stored_u64_set(const EmbedStoredU64SetCfg *args);
```

Writes a count into a stored form.

- `[in]`: args The parameters, as EmbedStoredU64SetCfg holds them \[BORROWS\].

> **Note:** On an embedded target the write stores the upper word only where it changes.

## Tables

### `embed_stored_u64_table` { #embed_stored_u64_table }

```c
EMBED_TABLE_STORAGE EmbedStoredU64Ns embed_stored_u64_table EMBED_UNUSED = {embed_stored_u64_get, embed_stored_u64_set};
```

The table of `embed_types`.h. A call through it folds to a direct call under the optimizer and LTO.

> **Note:** [`EMBED_TABLE_STORAGE`](embed_dispatch_layout.md#EMBED_TABLE_STORAGE) holds the table. Under nvcc each pass gets its own copy, and a kernel calls through it.

## Assertions

### `EMBED_SIZEOF(embed_stored_u64) == 8u`

```c
EMBED_STATIC_ASSERT(EMBED_SIZEOF(embed_stored_u64) == 8u, "embed_stored_u64 must take 8 bytes");
```

Asserts the stored form of a 64-bit count takes 8 bytes in each arm.

### `EMBED_SIZEOF(embed_u8) == 1u`

```c
EMBED_STATIC_ASSERT(EMBED_SIZEOF(embed_u8) == 1u, "embed_u8 must be exactly 8 bits: this target has no 8-bit type");
```

Asserts [`embed_u8`](#embed_u8) is exactly eight bits.

> **Note:** [`EMBED_SIZEOF`](embed_compiler_directives.md#EMBED_SIZEOF) counts in chars. A char of more than eight bits gives 1 here as well, so the next assertion holds the char to eight bits.

### `(embed_u8)0x100u == 0u`

```c
EMBED_STATIC_ASSERT((embed_u8)0x100u == 0u, "the char of this target is wider than 8 bits");
```

Asserts the char of the target is eight bits, and so each size below counts eight-bit bytes.

### `EMBED_SIZEOF(embed_u16) == 2u`

```c
EMBED_STATIC_ASSERT(EMBED_SIZEOF(embed_u16) == 2u, "embed_u16 must be exactly 16 bits");
```

Asserts [`embed_u16`](#embed_u16) is exactly sixteen bits.

### `EMBED_SIZEOF(embed_u32) == 4u`

```c
EMBED_STATIC_ASSERT(EMBED_SIZEOF(embed_u32) == 4u, "embed_u32 must be exactly 32 bits");
```

Asserts [`embed_u32`](#embed_u32) is exactly thirty-two bits.

### `EMBED_SIZEOF(embed_u64) == 8u`

```c
EMBED_STATIC_ASSERT(EMBED_SIZEOF(embed_u64) == 8u, "embed_u64 must be exactly 64 bits");
```

Asserts [`embed_u64`](#embed_u64) is exactly sixty-four bits.

### `EMBED_SIZEOF(embed_i8) == 1u`

```c
EMBED_STATIC_ASSERT(EMBED_SIZEOF(embed_i8) == 1u, "embed_i8 must be exactly 8 bits");
```

Asserts [`embed_i8`](#embed_i8) is exactly eight bits.

### `EMBED_SIZEOF(embed_i16) == 2u`

```c
EMBED_STATIC_ASSERT(EMBED_SIZEOF(embed_i16) == 2u, "embed_i16 must be exactly 16 bits");
```

Asserts [`embed_i16`](#embed_i16) is exactly sixteen bits.

### `EMBED_SIZEOF(embed_i32) == 4u`

```c
EMBED_STATIC_ASSERT(EMBED_SIZEOF(embed_i32) == 4u, "embed_i32 must be exactly 32 bits");
```

Asserts [`embed_i32`](#embed_i32) is exactly thirty-two bits.

### `EMBED_SIZEOF(embed_i64) == 8u`

```c
EMBED_STATIC_ASSERT(EMBED_SIZEOF(embed_i64) == 8u, "embed_i64 must be exactly 64 bits");
```

Asserts [`embed_i64`](#embed_i64) is exactly sixty-four bits.

### `(embed_size) ~(embed_size)0u == EMBED_SIZE_MAX`

```c
EMBED_STATIC_ASSERT((embed_size) ~(embed_size)0u == EMBED_SIZE_MAX,
                    "embed_size must have EMBED_SIZE_MAX as its largest value");
```

Asserts [`embed_size`](#embed_size) holds [`EMBED_SIZE_MAX`](embed_compiler_directives.md#EMBED_U8_TYPE) as its largest value.

### `(embed_address) ~(embed_address)0u == EMBED_ADDRESS_MAX`

```c
EMBED_STATIC_ASSERT((embed_address) ~(embed_address)0u == EMBED_ADDRESS_MAX,
                    "embed_address must have EMBED_ADDRESS_MAX as its largest value");
```

Asserts [`embed_address`](#embed_address) holds [`EMBED_ADDRESS_MAX`](embed_compiler_directives.md#EMBED_U8_TYPE) as its largest value.

### `EMBED_SIZEOF(embed_word) == EMBED_WORD_BITS / 8u`

```c
EMBED_STATIC_ASSERT(EMBED_SIZEOF(embed_word) == EMBED_WORD_BITS / 8u,
                    "embed_word must be exactly EMBED_WORD_BITS wide");
```

Asserts [`embed_word`](#embed_word) is [`EMBED_WORD_BITS`](#EMBED_WORD_BITS) wide.

> **Note:** A consumer derives every offset from this width at compile time. Nothing measures it at run time. A width that differs from what the code assumed has to fail the build.

### `EMBED_SIZEOF(embed_iword) == EMBED_SIZEOF(embed_word)`

```c
EMBED_STATIC_ASSERT(EMBED_SIZEOF(embed_iword) == EMBED_SIZEOF(embed_word),
                    "the signed word must be the same register as the word");
```

Asserts [`embed_iword`](#embed_iword) is the same size as [`embed_word`](#embed_word).

### `EMBED_SIZEOF(embed_index) == EMBED_INDEX_BITS / 8u`

```c
EMBED_STATIC_ASSERT(EMBED_SIZEOF(embed_index) == EMBED_INDEX_BITS / 8u,
                    "embed_index must be exactly EMBED_INDEX_BITS wide");
```

Asserts [`embed_index`](#embed_index) is [`EMBED_INDEX_BITS`](#EMBED_INDEX_BITS) wide.

### `EMBED_SIZEOF(embed_index) <= EMBED_SIZEOF(embed_word)`

```c
EMBED_STATIC_ASSERT(EMBED_SIZEOF(embed_index) <= EMBED_SIZEOF(embed_word),
                    "an index must fit the register that carries it");
```

Asserts [`embed_index`](#embed_index) is no larger than [`embed_word`](#embed_word).

### `EMBED_SIZEOF(embed_address) == EMBED_SIZEOF(void *)`

```c
EMBED_STATIC_ASSERT(EMBED_SIZEOF(embed_address) == EMBED_SIZEOF(void *),
                    "embed_address must have the size of a pointer");
```

Asserts [`embed_address`](#embed_address) has the size of a pointer, and so it holds each address whole.

### `EMBED_SIZEOF(EmbedEnumProbe) == 1u`

```c
EMBED_STATIC_ASSERT(EMBED_SIZEOF(EmbedEnumProbe) == 1u,
                    "EMBED_ENUM_BYTE gave an enum more than one byte here, so no enum retains its declared width "
                    "(TI: pass --small_enum)");
```

Asserts [`EMBED_ENUM_BYTE`](embed_compiler_directives.md#EMBED_ENUM_BYTE) gave the probe one byte.
