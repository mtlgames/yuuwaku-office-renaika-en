-- Heap headroom: logs each new low of free bytes and of the largest free block (sampled every frame).
--   sk.py emu.py DISC --out DIR --script tools/debug/warp.lua --script tools/debug/heap.lua --var "SCENE='SEL_PROJ'" ...
local ffi = require("ffi")
local function u32(a) return ffi.cast("uint32_t*", PCSX.getMemPtr() + a % 0x200000)[0] end
local low, low_block = 0x200000, 0x200000
L.on_frame(function(n)
  local heap = u32(0x80088C78)
  if heap < 0x80089000 or heap >= 0x80200000 then return end -- not set up yet
  local at, free, block = heap + 8, 0, 0
  for _ = 1, 4000 do -- header: size (multiple of 4) | 1 = used | 2 = last
    local head = u32(at)
    local size = head - head % 4
    if head % 2 == 0 then free, block = free + size, math.max(block, size) end
    if head % 4 >= 2 then
      if free < low then low = free; L.log("HEAP free " .. free .. " frame " .. n) end
      if block < low_block then low_block = block; L.log("HEAP largest " .. block .. " frame " .. n) end
      return
    end
    if size == 0 then return end -- mid-update
    at = at + size
  end
end)
