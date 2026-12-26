-- Glyph uploads (asm/vwf.asm `upload`) share a ring of 50 buffers that LoadImage reads later, by DMA. PCSX-Redux copies
-- at once, so a buffer reused too early shows only in DuckStation and on hardware. This stops the run with an error when
-- more than 50 uploads pass without a DrawSync(0). Needs emu.py --debugger; check.py --qa runs it with the smoke test.
local UPLOADS, SLOT, SLOTS = 0x800AF5C0, 204, 50
local since, total, overrun = 0, 0, nil
L.on_exec(0x8003837C, function() -- LoadImage(rect, data)
  local data = tonumber(PCSX.getRegisters().GPR.n.a1)
  if data < UPLOADS or data >= UPLOADS + SLOT * SLOTS then return end
  since, total = since + 1, total + 1
  if since > SLOTS and not overrun then overrun = L.frame end
end)
L.on_exec(0x800380D0, function() -- DrawSync(0): waits until the queue is empty
  if tonumber(PCSX.getRegisters().GPR.n.a0) == 0 then since = 0 end
end)
L.on_frame(function(n)
  if overrun then error("glyph ring overrun at frame " .. overrun) end
  if n % 600 == 0 then L.log("UPLOADS " .. total .. " frame " .. n) end
end)
