`include "parameters.sv"
`include "control.sv"

// =============================================================================
// Testbench - Control Unit (Multi-Cycle FSM)
// Jordan Sherey  |  CE 4304.001  |  Professor Swartz
//
// Walks the FSM through every instruction type and prints the control
// signals in each state.
// =============================================================================

module tb_control ;

  reg                  clk          ;
  reg                  rst          ;
  reg  [0:OPCODE_MSB]  opcode       ;
  reg                  Zero         ;

  wire [0:OPCODE_MSB]  alu_ctrl     ;
  wire                 alu_src_imm  ;
  wire                 reg_write    ;
  wire                 pc_write     ;
  wire                 branch_taken ;
  wire                 ir_write     ;
  wire                 halt         ;

  control dut (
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

  // Clock - 10ns period
  initial clk = 0 ;
  always #5 clk = ~clk ;

  // tick one clock and print signals
  task tick ;
    input [63:0] cycle_num ;
    begin
      @( posedge clk ) #1 ;
      $display("cycle=%0d  op=%06b  Zero=%b | ir=%b pc=%b reg_wr=%b alu_src_imm=%b alu_ctrl=%06b branch_taken=%b halt=%b",
        cycle_num, opcode, Zero,
        ir_write, pc_write, reg_write,
        alu_src_imm, alu_ctrl, branch_taken, halt) ;
    end
  endtask

  integer cycle ;

  // run one full instruction through all its states
  task run_instr ;
    input [63:0]         num_cycles ;
    input [8*32-1:0]     label ;
    input [0:OPCODE_MSB] op ;
    input                zero_flag ;
    integer i ;
    begin
      opcode = op ;
      Zero   = zero_flag ;
      $display("\n--- %0s ---", label) ;
      for( i = 0 ; i < num_cycles ; i = i + 1 ) begin
        cycle = cycle + 1 ;
        tick( cycle ) ;
      end
    end
  endtask

  initial begin
    $dumpfile("tb_control.vcd") ;
    $dumpvars(0, tb_control) ;

    cycle  = 0 ;
    rst    = 1 ;
    opcode = OP_NOP ;
    Zero   = 0 ;

    @( posedge clk ) #1 ;
    @( posedge clk ) #1 ;
    rst = 0 ;

    $display("=======================================================") ;
    $display("  Control Unit FSM Testbench") ;
    $display("=======================================================") ;

    run_instr( 4, "ADD  r3=r1+r2",                  OP_ADD,   0 ) ;
    run_instr( 4, "SUB  r3=r1-r2",                  OP_SUB,   0 ) ;
    run_instr( 4, "MUL  r3=r1*r2",                  OP_MUL,   0 ) ;
    run_instr( 4, "ADDI r2=r2+1 (i++)",             OP_ADDI,  0 ) ;
    run_instr( 4, "LOADI r1=0",                     OP_LOADI, 0 ) ;
    run_instr( 3, "CMP  r4 vs r2",                  OP_CMP,   0 ) ;
    run_instr( 4, "BNE  branch TAKEN (Zero=0)",     OP_BNE,   0 ) ;
    run_instr( 4, "BNE  branch NOT TAKEN (Zero=1)", OP_BNE,   1 ) ;
    run_instr( 3, "NOP",                            OP_NOP,   0 ) ;

    opcode = OP_HALT ;
    Zero   = 0 ;
    $display("\n--- HALT ---") ;
    repeat(4) begin
      cycle = cycle + 1 ;
      tick( cycle ) ;
    end

    $display("\n  Testbench complete.") ;
    $finish ;
  end

endmodule
