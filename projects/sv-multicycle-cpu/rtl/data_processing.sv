`ifndef DATA_PROCESSING_SV
`define DATA_PROCESSING_SV

`include "parameters.sv"
`include "ALU.sv"
`include "regfile.sv"

// =============================================================================
// Data Processing
// Jordan Sherey  |  CE 4304.001  |  Professor Swartz
// Wraps the ALU and register file.  Muxes immediate vs register operand.
// =============================================================================

module data_processing (
  input  clk,
  input  [0:OPCODE_MSB]          ctrl,          // ALU operation
  input  [0:NUM_REGFILE_ADDR_BITS-1] read_addr1,
  input  [0:NUM_REGFILE_ADDR_BITS-1] read_addr2,
  input  [0:NUM_REGFILE_ADDR_BITS-1] write_addr,
  input  [0:DATABUS_MSB]         data_in,       // immediate or memory data
  input  write_enable,                           // from control reg_write
  input  alu_src_imm,                            // from control
  input  select,                                 // 1=write ALU result, 0=write data_in
  output [0:DATABUS_MSB]         returnBus,      // ALU result
  output                         Zero            // ALU zero flag
) ;

  wire [0:DATABUS_MSB] busA ;
  wire [0:DATABUS_MSB] busB ;
  reg  [0:DATABUS_MSB] alu_bus2 ;
  reg  [0:DATABUS_MSB] write_data ;

  ALU alu1 (
    .bus1   ( busA      ),
    .bus2   ( alu_bus2  ),
    .opcode ( ctrl      ),
    .ALUout ( returnBus ),
    .Zero   ( Zero      )
  ) ;

  regfile reg_file (
    .clk          ( clk        ),
    .read_addr1   ( read_addr1 ),
    .read_addr2   ( read_addr2 ),
    .write_addr   ( write_addr ),
    .read_data1   ( busA       ),
    .read_data2   ( busB       ),
    .write_data   ( write_data ),
    .write_enable ( write_enable )
  ) ;

  always @( * ) begin
    alu_bus2   = alu_src_imm ? data_in   : busB       ;
    write_data = select      ? returnBus : data_in    ;
  end

endmodule

`endif
