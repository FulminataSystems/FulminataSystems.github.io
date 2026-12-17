`include "top.sv"

// =============================================================================
// Testbench - full CPU
// Jordan Sherey  |  CE 4304.001  |  Professor Swartz
//
// Runs both programs on their own CPU instance and checks the results:
//   Program 1 (0x1000): C = A + B           -> r3 = 8
//   Program 2 (0x1010): sum of 0..10 loop   -> r1 = 55, r2 = 11
// =============================================================================

module tb_top ;

  reg clk = 0 ;
  reg rst = 1 ;
  always #5 clk = ~clk ;   // 100 MHz

  top #( .START_ADDR( 13'h1000 ) ) cpu1 ( .clk( clk ), .rst( rst ) ) ;
  top #( .START_ADDR( 13'h1010 ) ) cpu2 ( .clk( clk ), .rst( rst ) ) ;

  integer errors = 0 ;
  integer cycles = 0 ;

  task check ;
    input [8*24-1:0] name ;
    input [0:DATABUS_MSB] got ;
    input [0:DATABUS_MSB] want ;
    begin
      if ( got === want )
        $display("  PASS  %0s = %0d", name, got) ;
      else begin
        $display("  FAIL  %0s = %0d (expected %0d)", name, got, want) ;
        errors = errors + 1 ;
      end
    end
  endtask

  initial begin
    $dumpfile("tb_top.vcd") ;
    $dumpvars(0, tb_top) ;

    repeat(2) @( posedge clk ) ;
    #1 rst = 0 ;

    // run until both CPUs halt (with a timeout)
    while ( !( cpu1.halt && cpu2.halt ) && cycles < 1000 ) begin
      @( posedge clk ) ;
      cycles = cycles + 1 ;
    end
    #1 ;

    $display("\nBoth programs halted after %0d cycles\n", cycles) ;

    $display("Program 1: C = A + B") ;
    check("r1 (A)",   cpu1.dp.reg_file.regfile_mem[1], 3) ;
    check("r2 (B)",   cpu1.dp.reg_file.regfile_mem[2], 5) ;
    check("r3 (C)",   cpu1.dp.reg_file.regfile_mem[3], 8) ;

    $display("\nProgram 2: sum of 0..10") ;
    check("r1 (sum)", cpu2.dp.reg_file.regfile_mem[1], 55) ;
    check("r2 (i)",   cpu2.dp.reg_file.regfile_mem[2], 11) ;

    if ( errors == 0 ) $display("\nALL TESTS PASSED\n") ;
    else               $display("\n%0d TEST(S) FAILED\n", errors) ;
    $finish ;
  end

endmodule
