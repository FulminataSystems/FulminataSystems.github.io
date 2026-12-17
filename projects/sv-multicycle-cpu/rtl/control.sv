`ifndef CONTROL_SV
`define CONTROL_SV

`include "parameters.sv"

// =============================================================================
// Control Unit - Multi-Cycle FSM
// Jordan Sherey  |  CE 4304.001  |  Professor Swartz
//
// States: FETCH -> DECODE -> EXECUTE -> WRITEBACK -> FETCH
//         FETCH -> DECODE -> EXECUTE -> BRANCH    -> FETCH  (BNE)
//         FETCH -> DECODE -> EXECUTE              -> FETCH  (CMP, NOP)
//         FETCH -> DECODE -> HALT                           (HALT)
//
// The ALU operation for the current instruction is held through EXECUTE,
// WRITEBACK and BRANCH, so the value written back (and the Zero flag the
// branch checks) always comes from the right operation.
// =============================================================================

module control (
  input  clk,
  input  rst,
  input  [0:OPCODE_MSB] opcode,   // from instruction_fields (IR)
  input  Zero,                    // from ALU

  output reg [0:OPCODE_MSB] alu_ctrl,
  output reg alu_src_imm,
  output reg reg_write,
  output reg pc_write,
  output reg branch_taken,
  output reg ir_write,
  output reg halt
) ;

  parameter [0:2] S_FETCH     = 3'd0 ;
  parameter [0:2] S_DECODE    = 3'd1 ;
  parameter [0:2] S_EXECUTE   = 3'd2 ;
  parameter [0:2] S_WRITEBACK = 3'd3 ;
  parameter [0:2] S_BRANCH    = 3'd4 ;
  parameter [0:2] S_HALT      = 3'd5 ;

  reg [0:2] state ;
  reg [0:2] next_state ;
  reg [0:OPCODE_MSB] opcode_reg ;

  // state register
  always @( posedge clk ) begin
    if ( rst ) state <= S_FETCH ;
    else       state <= next_state ;
  end

  // latch opcode at end of DECODE
  always @( posedge clk ) begin
    if ( rst )                    opcode_reg <= OP_NOP ;
    else if ( state == S_DECODE ) opcode_reg <= opcode ;
  end

  // next-state logic
  always @( * ) begin
    case ( state )
      S_FETCH     : next_state = S_DECODE ;
      S_DECODE    : next_state = ( opcode == OP_HALT ) ? S_HALT : S_EXECUTE ;
      S_EXECUTE   : begin
        case ( opcode_reg )
          OP_BNE  : next_state = S_BRANCH ;
          OP_NOP  : next_state = S_FETCH ;
          OP_CMP  : next_state = S_FETCH ;   // flags only, no writeback
          default : next_state = S_WRITEBACK ;
        endcase
      end
      S_WRITEBACK : next_state = S_FETCH ;
      S_BRANCH    : next_state = S_FETCH ;
      S_HALT      : next_state = S_HALT ;
      default     : next_state = S_FETCH ;
    endcase
  end

  // output logic
  always @( * ) begin
    alu_ctrl     = ALU_ADD ;
    alu_src_imm  = 1'b0 ;
    reg_write    = 1'b0 ;
    pc_write     = 1'b0 ;
    branch_taken = 1'b0 ;
    ir_write     = 1'b0 ;
    halt         = 1'b0 ;

    // ALU operation for the latched instruction, held in every state
    // after DECODE so WRITEBACK and BRANCH see the same result as EXECUTE
    if ( state == S_EXECUTE || state == S_WRITEBACK || state == S_BRANCH ) begin
      case ( opcode_reg )
        OP_ADD  :       alu_ctrl = ALU_ADD     ;
        OP_SUB  :       alu_ctrl = ALU_SUB     ;
        OP_MUL  :       alu_ctrl = ALU_MUL     ;
        OP_ADDI : begin alu_ctrl = ALU_ADD     ; alu_src_imm = 1'b1 ; end
        OP_LOADI: begin alu_ctrl = ALU_ADD     ; alu_src_imm = 1'b1 ; end   // r0 + imm
        OP_CMP  :       alu_ctrl = ALU_COMPARE ;
        OP_BNE  :       alu_ctrl = ALU_SUB     ;                          // Zero = (rs == rt)
        default :       alu_ctrl = ALU_ADD     ;
      endcase
    end

    case ( state )
      S_FETCH : begin
        ir_write = 1'b1 ;     // load IR from instruction memory
        pc_write = 1'b1 ;     // PC <- PC + 1
      end

      S_DECODE : ;            // register file reads happen combinationally

      S_EXECUTE : ;           // ALU runs with the operation set above

      S_WRITEBACK : begin
        case ( opcode_reg )
          OP_ADD, OP_SUB, OP_MUL, OP_ADDI, OP_LOADI : reg_write = 1'b1 ;
          default : ;
        endcase
      end

      S_BRANCH : begin
        if ( !Zero ) begin    // BNE: branch when rs != rt
          branch_taken = 1'b1 ;
          pc_write     = 1'b1 ;
        end
      end

      S_HALT : halt = 1'b1 ;

      default : ;
    endcase
  end

endmodule

`endif
