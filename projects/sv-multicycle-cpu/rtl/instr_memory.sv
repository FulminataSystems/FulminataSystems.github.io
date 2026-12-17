`ifndef INSTR_MEMORY_SV
`define INSTR_MEMORY_SV

`include "parameters.sv"

// =============================================================================
// Instruction Memory - ROM
// Jordan Sherey  |  CE 4304.001  |  Professor Swartz
//
// Harvard architecture - separate from data memory.
//
// Program 1 - C = A + B                       (starts at 0x1000)
//   LOADI r1, 3       // A = 3
//   LOADI r2, 5       // B = 5
//   ADD   r3, r1, r2  // C = A + B  -> r3 = 8
//   HALT
//
// Program 2 - sum = 0; for(i=0; i<=10; i++) sum += i;   (starts at 0x1010)
//   LOADI r1, 0       // sum = 0
//   LOADI r2, 0       // i   = 0
//   LOADI r4, 11      // loop limit (stop when i == 11)
//   ADD   r1, r1, r2  // sum += i          <- loop top, 0x1013
//   ADDI  r2, r2, 1   // i++
//   CMP   r4, r2      // compare limit vs i
//   BNE   r4, r2, 19  // if i != limit, PC = 0x1000 + 19 = 0x1013
//   HALT              // -> r1 = 55
//
// Instruction encoding  [0:29]  reverse-endian
//   [0:5]   opcode
//   [6:9]   rd
//   [10:13] rs
//   [14:17] rt
//   [18:29] immediate (12-bit; branch target offset from 0x1000)
// =============================================================================

module instr_memory (
  input  [0:ADDRESS_MSB] addr,
  output reg [0:INSTRUCTION_MSB] instruction
) ;

  reg [0:INSTRUCTION_MSB] mem [0:ADDRESS_SPACE-1] ;

  integer k ;

  initial begin
    // zero everything first
    for( k = 0 ; k < ADDRESS_SPACE ; k = k + 1 )
      mem[k] = 0 ;

    // ------------------------------------------------------------------
    // Program 1 - C = A + B   (0x1000)
    // ------------------------------------------------------------------
    mem[13'h1000] = { OP_LOADI, 4'd1, 4'd0, 4'd0, 12'd3  } ;  // r1 = 3
    mem[13'h1001] = { OP_LOADI, 4'd2, 4'd0, 4'd0, 12'd5  } ;  // r2 = 5
    mem[13'h1002] = { OP_ADD,   4'd3, 4'd1, 4'd2, 12'd0  } ;  // r3 = r1 + r2
    mem[13'h1003] = { OP_HALT,  4'd0, 4'd0, 4'd0, 12'd0  } ;

    // ------------------------------------------------------------------
    // Program 2 - for loop sum   (0x1010)
    // ------------------------------------------------------------------
    mem[13'h1010] = { OP_LOADI, 4'd1, 4'd0, 4'd0, 12'd0  } ;  // r1 = 0 (sum)
    mem[13'h1011] = { OP_LOADI, 4'd2, 4'd0, 4'd0, 12'd0  } ;  // r2 = 0 (i)
    mem[13'h1012] = { OP_LOADI, 4'd4, 4'd0, 4'd0, 12'd11 } ;  // r4 = 11 (limit)
    mem[13'h1013] = { OP_ADD,   4'd1, 4'd1, 4'd2, 12'd0  } ;  // sum += i
    mem[13'h1014] = { OP_ADDI,  4'd2, 4'd2, 4'd0, 12'd1  } ;  // i++
    mem[13'h1015] = { OP_CMP,   4'd0, 4'd4, 4'd2, 12'd0  } ;  // CMP r4, r2
    mem[13'h1016] = { OP_BNE,   4'd0, 4'd4, 4'd2, 12'd19 } ;  // if r4 != r2 goto 0x1013
    mem[13'h1017] = { OP_HALT,  4'd0, 4'd0, 4'd0, 12'd0  } ;
  end

  always @( * )
    instruction = mem[addr] ;

endmodule

`endif
