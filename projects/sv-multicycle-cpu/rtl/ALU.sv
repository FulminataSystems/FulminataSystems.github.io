`ifndef ALU_SV
`define ALU_SV

`include "parameters.sv"

// =============================================================================
// ALU
// Jordan Sherey  |  CE 4304.001  |  Professor Swartz
// =============================================================================

module ALU (
  input  [0:DATABUS_MSB]  bus1,
  input  [0:DATABUS_MSB]  bus2,
  input  [0:OPCODE_MSB]   opcode,
  output reg [0:DATABUS_MSB] ALUout,
  output reg CarryOut,
  output reg Negative,
  output reg Zero,
  output reg oVerflow
) ;

  always @( * ) begin
    ALUout   = 0 ;
    CarryOut = 0 ;
    oVerflow = 0 ;

    case( opcode )
      ALU_ADD : begin
        ALUout   = bus1 + bus2 ;
        CarryOut = ( (bus1 + bus2) < bus1 ) ;
      end
      ALU_SUB : begin
        ALUout = bus1 - bus2 ;
      end
      ALU_MUL : begin
        ALUout = bus1 * bus2 ;
      end
      ALU_COMPARE : begin
        ALUout   = bus1 - bus2 ;
        CarryOut = ( bus1 >= bus2 ) ;
      end
      default : ALUout = 0 ;
    endcase

    Negative = ALUout[0] ;           // index 0 is MSB in reverse-endian
    Zero     = ( ALUout == 0 ) ;
  end

endmodule

`endif
