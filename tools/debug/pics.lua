-- Picture viewer (run through pics.py): warp to HO_OP_1, overwrite its code behind the first box with a loop that shows
-- one full-screen picture per pass (fadeout, loadbg, fadein), and shoot each one. PICS_FILE sets PICS = { "NAME", .. },
-- CODE (the loop's bytes, natives as addresses), AT (its code offset), NAME_AT, GATE_AT (operand of the jump that
-- waits), LOOP_FROM, and SIG / SIG_AT / CALL (the disc's HO_OP_1).
SCENE = "HO_OP_1"
dofile(DEBUG_DIR .. "/warp.lua")
dofile(PICS_FILE)
local ffi = require("ffi")
local ram = PCSX.getMemPtr()
local MESSAGE = 0x800160C8
local function u32(at) return ffi.cast("uint32_t*", ram + at) end -- unaligned is fine on the host

-- counts loadbg calls at 0x8000C400, then goes on to loadbg
local STUB = { 0x3C088001, 0x8D09C400, 0x00000000, 0x25290001, 0x0800555A, 0xAD09C400 }
local base, count, due = nil, 0, nil

local function set_name(k)
  ffi.fill(ram + base + NAME_AT, 13)
  ffi.copy(ram + base + NAME_AT, PICS[k])
end

L.on_frame(function(n)
  if not base then
    if ram[0xC101] == 1 then
      for i = SIG_AT, 0x200000 - #SIG do
        local b = i - SIG_AT
        if ram[i] == 0x10 and ram[b + CALL] == 0x80 and u32(b + CALL + 1)[0] == MESSAGE
           and ffi.string(ram + i, #SIG) == SIG then
          base = b
          for k, w in ipairs(STUB) do u32(0xC300 + (k - 1) * 4)[0] = w end
          u32(0xC400)[0] = 0
          ffi.copy(ram + base + AT, CODE)
          set_name(1)
          L.log("CODE frame " .. n)
          break
        end
      end
    end
    assert(base or n < 3000, "pics.lua: HO_OP_1 code not found")
    return
  end
  local now = u32(0xC400)[0]
  if now == 0 then
    if n % 60 == 0 then L.press("circle", 6) end -- past HO_OP_1's first box
    return
  end
  if now ~= count then
    count, due = now, n + 100
    u32(base + GATE_AT)[0] = GATE_SELF
  end
  if due and n >= due then
    due = nil
    L.shot(PICS[count] .. ".png")
    L.log("PIC " .. PICS[count])
    if not PICS[count + 1] then L.log("DONE"); L.stop() return end
    set_name(count + 1)
    u32(base + GATE_AT)[0] = LOOP_FROM
  end
end)
