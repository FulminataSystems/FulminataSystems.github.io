`ifndef INSTRUCTION_FIELDS_SV
`define INSTRUCTION_FIELDS_SV

`include "parameters.sv"

// =============================================================================
// Instruction Fields Decoder
// Jordan Sherey  |  CE 4304.001  |  Professor Swartz
// Slices a 30-bit reverse-endian instruction into its fields.
// =============================================================================

module instruction_fields (
  input  [0:INSTRUCTION_MSB] instruction,
  output [0:OPCODE_MSB]      opcode,
  output [0:3]               Register_Rd,
  output [0:3]               Register_Rs,
  output [0:3]               Register_Rt,
  output [0:IMM_MSB]         immediate
) ;

  assign opcode      = instruction[OPCODE_LSB : OPCODE_MSB_IDX] ;
  assign Register_Rd = instruction[RD_LSB     : RD_MSB_IDX]     ;
  assign Register_Rs = instruction[RS1_LSB    : RS1_MSB_IDX]    ;
  assign Register_Rt = instruction[RS2_LSB    : RS2_MSB_IDX]    ;
  assign immediate   = instruction[IMM_LSB    : IMM_MSB_IDX]    ;

endmodule

`endif
