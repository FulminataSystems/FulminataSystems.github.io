`ifndef TOP_SV
`define TOP_SV

`include "parameters.sv"
`include "instr_memory.sv"
`include "instruction_fields.sv"
`include "control.sv"
`include "data_processing.sv"

// =============================================================================
// Top-Level Module
// Jordan Sherey  |  CE 4304.001  |  Professor Swartz
//
// Connects PC, instruction memory, instruction register, decode,
// FSM control and the data processing datapath.
//
//  PC -> instr_memory -> IR -> instruction_fields -> control (FSM)
//                                     |                 |
//                                     v                 v
//                              data_processing (regfile + ALU)
//
// START_ADDR picks which program in instr_memory runs after reset.
// =============================================================================

module top #(
  parameter [0:ADDRESS_MSB] START_ADDR = PROGRAM_LOAD_ADDR
) (
  input clk,
  input rst
) ;

  // --------------------------------------------------------------------------
  // PC and instruction register
  // --------------------------------------------------------------------------
  reg  [0:ADDRESS_MSB]     PC ;
  reg  [0:INSTRUCTION_MSB] IR ;
  wire [0:INSTRUCTION_MSB] instruction ;   // instruction memory output

  // --------------------------------------------------------------------------
  // Decoded instruction fields (from IR)
  // --------------------------------------------------------------------------
  wire [0:OPCODE_MSB] opcode    ;
  wire [0:3]          reg_rd    ;
  wire [0:3]          reg_rs    ;
  wire [0:3]          reg_rt    ;
  wire [0:IMM_MSB]    immediate ;

  // --------------------------------------------------------------------------
  // Control signals
  // --------------------------------------------------------------------------
  wire [0:OPCODE_MSB] alu_ctrl     ;
  wire                alu_src_imm  ;
  wire                reg_write    ;
  wire                pc_write     ;
  wire                branch_taken ;
  wire                ir_write     ;
  wire                halt         ;

  // --------------------------------------------------------------------------
  // Datapath signals
  // --------------------------------------------------------------------------
  wire [0:DATABUS_MSB] alu_result ;
  wire                 Zero       ;

  // sign-extend immediate to data bus width for ALU input
  wire [0:DATABUS_MSB] imm_extended ;
  assign imm_extended = { {(DATABUS_SIZE - IMM_WIDTH){immediate[0]}}, immediate } ;

  // --------------------------------------------------------------------------
  // Instruction register - holds the current instruction for DECODE,
  // EXECUTE, WRITEBACK and BRANCH while the PC moves ahead
  // --------------------------------------------------------------------------
  always @( posedge clk ) begin
    if ( rst )
      IR <= 0 ;
    else if ( ir_write )
      IR <= instruction ;
  end

  // --------------------------------------------------------------------------
  // PC update - synchronous
  // --------------------------------------------------------------------------
  always @( posedge clk ) begin
    if ( rst )
      PC <= START_ADDR ;
    else if ( halt )
      PC <= PC ;                          // freeze on HALT
    else if ( pc_write ) begin
      if ( branch_taken )
        // branch target: load address + immediate
        PC <= PROGRAM_LOAD_ADDR + { 1'b0, immediate } ;
      else
        PC <= PC + 1 ;                    // normal advance
    end
  end

  // --------------------------------------------------------------------------
  // Module instantiations
  // --------------------------------------------------------------------------
  instr_memory imem (
    .addr        ( PC          ),
    .instruction ( instruction )
  ) ;

  instruction_fields ifields (
    .instruction ( IR          ),
    .opcode      ( opcode      ),
    .Register_Rd ( reg_rd      ),
    .Register_Rs ( reg_rs      ),
    .Register_Rt ( reg_rt      ),
    .immediate   ( immediate   )
  ) ;

  control ctrl (
    .clk          ( clk          ),
    .rst          ( rst          ),
    .opcode       ( opcode       ),
    .Zero         ( Zero         ),
    .alu_ctrl     ( alu_ctrl     ),
    .alu_src_imm  ( alu_src_imm  ),
    .reg_write    ( reg_write    ),
    .pc_write     ( pc_write     ),
    .branch_taken ( branch_taken ),
    .ir_write     ( ir_write     ),
    .halt         ( halt         )
  ) ;

  data_processing dp (
    .clk          ( clk          ),
    .ctrl         ( alu_ctrl     ),
    .read_addr1   ( reg_rs       ),
    .read_addr2   ( reg_rt       ),
    .write_addr   ( reg_rd       ),
    .data_in      ( imm_extended ),
    .write_enable ( reg_write    ),
    .alu_src_imm  ( alu_src_imm  ),
    .select       ( 1'b1         ),  // always write ALU result back
    .returnBus    ( alu_result   ),
    .Zero         ( Zero         )
  ) ;

endmodule

`endif
