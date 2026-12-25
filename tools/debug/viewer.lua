-- String viewer (run through view.py): warp to HO_OP_1, turn its first message block into a loop, and give each
-- pass the next page of strings in the game's own message box. PAGES_FILE sets PAGES = { {tag, s1, s2, s3}, ... }.
-- Each page gets a proof shot <tag>.png and a "SHOWN id..." log line.
SCENE = "HO_OP_1"
dofile(DEBUG_DIR .. "/warp.lua") -- emu.py runs a copy of this file, so view.py passes the real folder
dofile(PAGES_FILE)
local ffi = require("ffi")

local HOOK = { -- msghook.asm assembled
  0x8CA80000, 0x3C0B8001, 0x256BC400, 0x91090000, 0x340A000C, 0x112A0008, 0x00000000, 0x8D6C0000,
  0x8D6D0004, 0x11800004, 0x25AD0001, 0xAD6D0004, 0x01802021, 0x25650008, 0x08005832, 0x00000000,
}
local TABLE, MESSAGE, HOOKAT = 0x8005A850, 0x800160C8, 0x8000C300
-- HO_OP_1 code offsets (it opens the message window itself): the first block's strings start at 198, its wait
-- ends at 374, its `message` call is at 330
local LOOP_FROM, LOOP_AT, SIG_AT, CALL_AT = 198, 374, 235, 330
-- 0x10, u16 length 13, the SJIS of that block's first line: nothing the loader patches
local SIG = "\16\13\0\130\177\130\231\130\177\130\231\130\193\129\66\0"

local ram = PCSX.getMemPtr()
local function u32(a) return ffi.cast("uint32_t*", ram + a % 0x200000) end
local function put(page) -- page = {tag, strings...}
  local n = 1
  ffi.copy(ram + 0xC500, "")
  u32(0x8000C408)[0] = 0x8000C500
  for i = 2, #page do
    local at = 0x8000C500 + (i - 1) * 0x100
    ffi.copy(ram + at % 0x200000, page[i])
    u32(0x8000C408 + (i - 1) * 4)[0] = at
    n = i
  end
  u32(0x8000C400)[0] = n
end

local function u32_at(off) return ffi.cast("uint32_t*", ram + off)[0] end

local page, hooked, patched, seen, shoot_at, press_at = 1, false, false, 0, nil, nil
L.on_frame(function(n)
  -- scripts get each native's address from the table when they load, so hook it as soon as the EXE is in
  if not hooked and u32(TABLE)[0] == MESSAGE then
    for k, w in ipairs(HOOK) do u32(HOOKAT)[k - 1] = w end
    u32(0x8000C400)[0], u32(0x8000C404)[0] = 0, 0
    u32(TABLE)[0] = HOOKAT
    hooked = true
  end
  if not patched and ram[0xC101] == 1 then
    for i = SIG_AT, 0x200000 - #SIG do
      local base = i - SIG_AT
      -- the running copy is the one whose `message` operand is already an address
      if ram[i] == 16 and ffi.string(ram + i, #SIG) == SIG and ram[base + CALL_AT] == 0x80
         and u32_at(base + CALL_AT + 1) == HOOKAT then
        local jump = string.char(0x11, LOOP_FROM % 256, 0, 0, 0)
        ffi.copy(ram + base + LOOP_AT, jump, 5)
        put(PAGES[page])
        patched = true
        L.log(string.format("LOOP code at %06X frame %d", base, n))
        break
      end
    end
    assert(patched or n < 2000, "viewer.lua: HO_OP_1 code not found")
    return
  end
  if not patched then return end
  if DUMP and n == 2900 then L.dump_ram("ram.bin") end
  local count = u32(0x8000C404)[0]
  if count ~= seen then seen, shoot_at, press_at = count, n + 120, nil end
  if shoot_at and n >= shoot_at then
    local p = PAGES[page]
    L.shot(p[1] .. ".png")
    L.log("SHOWN " .. p[1])
    page, shoot_at = page + 1, nil
    if not PAGES[page] then L.stop() return end
    put(PAGES[page])
    press_at = n
  end
  if press_at and n >= press_at then L.press("circle", 6); press_at = n + 60 end
end)
