# Multi-Cycle CPU in SystemVerilog

A small multi-cycle processor with a custom instruction set, written in SystemVerilog and verified in simulation with Icarus Verilog. Built for CE 4304 (Computer Architecture) at UT Dallas.

It runs two test programs:

| Program | Start address | What it does | Result |
|---|---|---|---|
| 1 | `0x1000` | `C = A + B` with A = 3, B = 5 | `r3 = 8` |
| 2 | `0x1010` | `for (i = 0; i <= 10; i++) sum += i;` | `r1 = 55` |

![Program 2 register trace](docs/program2_trace.png)

## Architecture

- **Datapath:** 24-bit, with a 16 × 24-bit register file (`r0` always reads 0)
- **Instructions:** 30 bits wide, stored in a separate instruction ROM (Harvard architecture), with a 13-bit address space
- **Bit ordering:** reverse-endian buses (`[0:MSB]`), where index 0 is the most significant bit
- **Control:** a multi-cycle finite state machine

```
PC -> instr_memory -> IR -> instruction_fields -> control (FSM)
                                    |                  |
                                    v                  v
                             data_processing (regfile + ALU)
```

### Control FSM

| Instruction | States | Cycles |
|---|---|---|
| ADD, SUB, MUL, ADDI, LOADI | FETCH → DECODE → EXECUTE → WRITEBACK | 4 |
| CMP, NOP | FETCH → DECODE → EXECUTE | 3 |
| BNE | FETCH → DECODE → EXECUTE → BRANCH | 4 |
| HALT | FETCH → DECODE → HALT (stays) | — |

### Instruction format

| Bits | Field |
|---|---|
| `[0:5]` | opcode |
| `[6:9]` | rd |
| `[10:13]` | rs |
| `[14:17]` | rt |
| `[18:29]` | 12-bit immediate (branch target = `0x1000 + imm`) |

### Instruction set

| Opcode | Mnemonic | Operation |
|---|---|---|
| 0 | NOP | — |
| 1 | ADD | rd = rs + rt |
| 2 | SUB | rd = rs − rt |
| 3 | MUL | rd = rs × rt |
| 4 | ADDI | rd = rs + imm |
| 5 | LOADI | rd = r0 + imm |
| 6 | CMP | sets flags from rs − rt (no writeback) |
| 7 | BNE | if rs ≠ rt, PC = 0x1000 + imm |
| 63 | HALT | stop |

## Files

```
rtl/
  parameters.sv          bus widths, field positions, opcodes
  ALU.sv                 ADD, SUB, MUL, COMPARE with Zero/Negative/Carry flags
  regfile.sv             16 x 24-bit register file, r0 hardwired to 0
  instruction_fields.sv  splits an instruction into opcode, rd, rs, rt, imm
  data_processing.sv     ALU + register file + immediate mux
  control.sv             multi-cycle FSM
  instr_memory.sv        ROM holding both test programs
  top.sv                 PC, instruction register, wiring
tb/
  tb_top.sv              runs both programs and checks the results
  tb_control.sv          steps the FSM through every instruction type
```

## Run it

With [Icarus Verilog](https://steveicarus.github.io/iverilog/):

```bash
make test       # full CPU: both programs, pass/fail checks
make control    # control FSM signal trace
```

Expected output from `make test`:

```
Both programs halted after 180 cycles

Program 1: C = A + B
  PASS  r1 (A) = 3
  PASS  r2 (B) = 5
  PASS  r3 (C) = 8

Program 2: sum of 0..10
  PASS  r1 (sum) = 55
  PASS  r2 (i) = 11

ALL TESTS PASSED
```

Each run also writes a `.vcd` file that you can open in GTKWave to view the waveforms.
