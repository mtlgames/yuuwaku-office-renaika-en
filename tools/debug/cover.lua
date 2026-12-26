-- Coverage viewer (run through cover.py): warp to HO_OP_1, loop its first message block, and give each pass the next
-- text call of the built scripts, through the game's own native. PAGES_FILE sets PAGES = { {tag, native, wait native,
-- kind, strings...}, ... } and LOOP = { from, at, call, sig_at, sig } (code offsets in the disc's HO_OP_1).
-- One shot per screen, <tag>_<n>.png, taken once the text stands still; "TEXT <tag>" is logged per call.
SCENE = "HO_OP_1"
dofile(DEBUG_DIR .. "/warp.lua") -- emu.py runs a copy of this file, so cover.py passes the real folder
dofile(PAGES_FILE)
local ffi = require("ffi")

local HOOK = { -- coverhook.asm assembled
  0x8CA80000, 0x3C0B8001, 0x256BC400, 0x91090000, 0x8D6C0000, 0x340A000C, 0x11800011, 0x00000000, 0x112A0007,
  0x8D6D0004, 0x8D790008, 0x25AD0001, 0xAD6D0004, 0x01802021, 0x03200008, 0x25650010, 0x8D79000C, 0x00000000,
  0x13200005, 0x00000000, 0xAD60000C, 0x24040001, 0x03200008, 0x2565000C, 0x08005832, 0x00000000,
}
local TABLE, MESSAGE, HOOKAT, BLOCK = 0x8005A850, 0x800160C8, 0x8000C300, 0x8000C400
local BUFFERS, ROOM = { 0x8000C500, 0x8000D200 }, 0xD00 -- two, so a page is still whole while it is on screen
local STILL, STALL = 12, 1500

local ram = PCSX.getMemPtr()
local function u32(a) return ffi.cast("uint32_t*", ram + a % 0x200000) end
local function u16(a) return ffi.cast("uint16_t*", ram + a % 0x200000)[0] end

local function put(i)
  local page, at = PAGES[i], BUFFERS[i % 2 + 1]
  local last = at + ROOM
  for k = 5, #page do
    assert(at + #page[k] < last, "cover.lua: page too long " .. page[1])
    ffi.copy(ram + at % 0x200000, page[k])
    u32(BLOCK + 0x10 + (k - 5) * 4)[0] = at
    at = at + #page[k] + 1
  end
  u32(BLOCK + 8)[0] = page[2]
  u32(BLOCK)[0] = #page - 4
end

local function find_window() -- the message box: 19 columns, 3 rows, queue of 1024 (asm/vwf.asm, W_*)
  for a = 0x80090000, 0x801FFF00, 4 do
    if u16(a + 0xC) == 19 and u16(a + 0xE) == 3 and u16(a + 0x10) == 0x400 and u32(a + 0x44)[0] >= 0x80000000 then
      return a
    end
  end
end

local hooked, patched, window = false, false, nil
local shown, screens, since, mark, still, quiet = 0, 0, 0, nil, 0, 0
local put_due = false
L.on_frame(function(n)
  if not hooked and u32(TABLE)[0] == MESSAGE then -- scripts take a native's address from the table when they load
    for k, w in ipairs(HOOK) do u32(HOOKAT)[k - 1] = w end
    for i = 0, 3 do u32(BLOCK)[i] = 0 end
    u32(TABLE)[0] = HOOKAT
    hooked = true
  end
  if not patched then
    if ram[0xC101] == 1 then
      for i = LOOP.sig_at, 0x200000 - #LOOP.sig do
        local base = i - LOOP.sig_at
        if ram[i] == 0x10 and ram[base + LOOP.call] == 0x80
           and ffi.cast("uint32_t*", ram + base + LOOP.call + 1)[0] == HOOKAT
           and ffi.string(ram + i, #LOOP.sig) == LOOP.sig then
          ffi.copy(ram + base + LOOP.at, string.char(0x11, LOOP.from % 256, math.floor(LOOP.from / 256), 0, 0), 5)
          put(1)
          patched, since = true, n
          L.log("LOOP frame " .. n)
          break
        end
      end
    end
    assert(patched or n < 3000, "cover.lua: HO_OP_1 code not found")
    return
  end
  local count = u32(BLOCK + 4)[0]
  if count ~= shown then
    shown, screens, since, still, quiet = count, 0, n, 0, 6
    put_due = true
    u32(BLOCK + 12)[0] = PAGES[shown][3] -- only now: the page before still had its own wait to come
    for _, id in ipairs(PAGES[shown].ids) do L.log("TEXT " .. id) end
    window = window or find_window()
    assert(window, "cover.lua: no message box")
  end
  if shown == 0 then return end
  if n - since > STALL then
    L.log("STALL " .. PAGES[shown][1])
    L.stop()
    return
  end
  local page = PAGES[shown]
  if put_due and n >= since + 4 and u32(BLOCK + 12)[0] == 0 then
    put_due = false
    if PAGES[shown + 1] then put(shown + 1) else u32(BLOCK)[0] = 0 end
  end
  local now = u16(window + 0x48) * 65536 + u16(window + 0x4C)
  still = now == mark and still + 1 or 0
  mark = now
  if quiet > 0 then quiet = quiet - 1; still = 0; return end
  local ready
  if page[4] == "text" then ready = still >= STILL and u16(window + 0x48) > 0
  elseif page[4] == "yesno" then ready = still >= 40 and not put_due
  else ready = still >= 40 end
  if ready then
    screens = screens + 1
    L.shot(page[1] .. "_" .. screens .. ".png")
    L.press("circle", 4)
    quiet, since = 10, n
    if not PAGES[shown + 1] and screens >= page_screens(page) then L.log("DONE"); L.stop() end
  end
end)

function page_screens(page) -- waits inside the text, plus the last one
  local waits = 1
  if page[4] == "text" then
    for k = 5, #page do
      for _ in page[k]:gmatch("%%m") do waits = waits + 1 end
      for _ in page[k]:gmatch("\12") do waits = waits + 1 end
    end
  end
  return waits
end
