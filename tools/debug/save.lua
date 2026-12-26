-- With warp.lua and SCENE='SAVELOAD': the screen opens as "save", not "load". The variable SaveLoad is 0 after a warp, so
-- every `SaveLoad ==` in the loaded SAVELOAD and CARDCHK becomes `SaveLoad ~=` (opcode 5c -> 5d).
-- From a savestate in play, the next morning opens the save screen:
--   sk.py emu.py DISC --state-in S --sav CARD.mcd --script tools/debug/warp.lua --script tools/debug/save.lua \
--     --var "SCENE='SAVELOAD'"
local ffi = require("ffi")
-- a string of the built script, and how many bytes before it the first `SaveLoad ==` stands (`70 variable 00 ..`); its
-- variable number, another one in each script, then finds the rest
local SCRIPTS = { { "Please select the data to load", 24 }, { "The memory card is not formatted", 91 } }
local LEN = 1700
L.on_frame(function(n)
  local p = PCSX.getMemPtr()
  if p[0xC101] ~= 1 then return end -- latched by warp.lua once SAVELOAD runs
  local ram = ffi.string(p, 0x200000)
  for _, s in ipairs(SCRIPTS) do
    local text = ram:find(s[1], 1, true)
    while text do
      local first = text - s[2]
      -- variable 0: the file as read, not yet the running copy
      if ram:byte(first) == 0x70 and ram:byte(first + 13) == 0x5C and ram:sub(first + 1, first + 2) ~= "\0\0" then
        local head = ram:sub(first, first + 3) .. "\32\0\128\51\0"
        for i = first, first + LEN do
          if ram:sub(i, i + 8) == head then
            p[i + 12] = 0x5D
            L.log(string.format("SAVE MODE %06X frame %d", i - 1, n))
          end
        end
      end
      text = ram:find(s[1], text + 1, true)
    end
  end
end)
