# Run in the OpenDoors source tree. Its UTF-8 output translates only the upper
# half of CP437, so card suits and arrows (1 to 31) would reach a modern
# terminal as control codes. Send them as the pictures they are. The codes a
# terminal needs, and NUL, stay as they are.
file(READ src/ODCom.c source)
if(source MATCHES "ODLowGlyph")
    return()
endif()

function(swap old new)
    string(FIND "${source}" "${old}" at)
    if(at EQUAL -1)
        message(FATAL_ERROR "OpenDoors has changed, cannot find: ${old}")
    endif()
    string(REPLACE "${old}" "${new}" source "${source}")
    set(source "${source}" PARENT_SCOPE)
endfunction()

swap("/* Also used for counted display buffers, which may contain NULs. */"
"static const WORD low_glyphs[32] = {
   0, 0x263A, 0x263B, 0x2665, 0x2666, 0x2663, 0x2660, 0,
   0, 0, 0, 0x2642, 0x2640, 0, 0x266B, 0x263C,
   0x25BA, 0x25C4, 0x2195, 0x203C, 0x00B6, 0x00A7, 0x25AC, 0x21A8,
   0x2191, 0x2193, 0x2192, 0, 0x221F, 0x2194, 0x25B2, 0x25BC
};

static WORD ODLowGlyph(BYTE character)
{
   return character < 32 ? low_glyphs[character] : 0;
}

/* Also used for counted display buffers, which may contain NULs. */")
swap("   WORD ch;
   if(character < 128)
   {"
"   WORD ch = ODLowGlyph(character);
   if(ch == 0 && character < 128)
   {")
swap("   ch = cp437_unicode_table[character - 128];
   if(ch < 0x800U)"
"   if(ch == 0) ch = cp437_unicode_table[character - 128];
   if(ch < 0x800U)")
swap("      if(buf[pos] < 128)
         increment = 1;
      else {
         WORD val = cp437_unicode_table[buf[pos] - 128];"
"      WORD val = ODLowGlyph(buf[pos]);
      if(val == 0 && buf[pos] < 128)
         increment = 1;
      else {
         if(val == 0) val = cp437_unicode_table[buf[pos] - 128];")
file(WRITE src/ODCom.c "${source}")
