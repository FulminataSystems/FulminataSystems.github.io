`ifndef REGFILE_SV
`define REGFILE_SV

`include "parameters.sv"

// =============================================================================
// Register File
// Jordan Sherey  |  CE 4304.001  |  Professor Swartz
// 16 x 24-bit registers, reverse-endian.  R0 hardwired to 0.
// =============================================================================

module regfile (
  input  clk,
  input  [0:NUM_REGFILE_ADDR_BITS-1] read_addr1,
  input  [0:NUM_REGFILE_ADDR_BITS-1] read_addr2,
  input  [0:NUM_REGFILE_ADDR_BITS-1] write_addr,
  output reg [0:DATABUS_MSB] read_data1,
  output reg [0:DATABUS_MSB] read_data2,
  input  [0:DATABUS_MSB] write_data,
  input  write_enable
) ;

  reg [0:DATABUS_MSB] regfile_mem [0:NUM_REGS-1] ;

  integer index ;

  initial begin
    for( index = 0 ; index < NUM_REGS ; index = index + 1 )
      regfile_mem[index] = 0 ;
  end

  // synchronous write - R0 protected
  always @( posedge clk ) begin
    if( write_enable && (write_addr != 0) )
      regfile_mem[write_addr] <= write_data ;
  end

  // combinational read - R0 always returns 0
  always @( * ) begin
    read_data1 = ( read_addr1 == 0 ) ? 0 : regfile_mem[read_addr1] ;
    read_data2 = ( read_addr2 == 0 ) ? 0 : regfile_mem[read_addr2] ;
  end

endmodule

`endif
