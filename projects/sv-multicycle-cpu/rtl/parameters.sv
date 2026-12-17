`ifndef PARAMETERS_SV
`define PARAMETERS_SV

//=============================================================================
//============================= Databus =======================================
//=============================================================================
parameter DATABUS_SIZE = 24 ;
parameter DATABUS_MSB  = DATABUS_SIZE - 1 ;

//=============================================================================
//============================= Address =======================================
//=============================================================================
parameter ADDRESS_WIDTH = 13 ;
parameter ADDRESS_MSB   = ADDRESS_WIDTH - 1 ;
parameter ADDRESS_SPACE = (1 << ADDRESS_WIDTH) ;

//=============================================================================
//============================= Register File =================================
//=============================================================================
parameter NUM_REGFILE_ADDR_BITS = 4 ;
parameter NUM_REGS              = (1 << NUM_REGFILE_ADDR_BITS) ;

//=============================================================================
//============================= Instruction & Opcodes =========================
//=============================================================================
parameter INSTRUCTION_WIDTH = 30 ;
parameter INSTRUCTION_MSB   = INSTRUCTION_WIDTH - 1 ;

parameter OPCODE_WIDTH = 6 ;
parameter OPCODE_MSB   = OPCODE_WIDTH - 1 ;

parameter IMM_WIDTH = 12 ;
parameter IMM_MSB   = IMM_WIDTH - 1 ;

parameter [0:ADDRESS_MSB] PROGRAM_LOAD_ADDR = 13'h1000 ;

//=============================================================================
//=========== Field indices ===================================================
//=============================================================================
parameter OPCODE_LSB    = 0  ;
parameter OPCODE_MSB_IDX= 5  ;
parameter RD_LSB        = 6  ;
parameter RD_MSB_IDX    = 9  ;
parameter RS1_LSB       = 10 ;
parameter RS1_MSB_IDX   = 13 ;
parameter RS2_LSB       = 14 ;
parameter RS2_MSB_IDX   = 17 ;
parameter IMM_LSB       = 18 ;
parameter IMM_MSB_IDX   = 29 ;

//=============================================================================
//===========OPCODES ==========================================================
//=============================================================================
parameter [0:5] OP_NOP   = 6'd0  ;
parameter [0:5] OP_ADD   = 6'd1  ;
parameter [0:5] OP_SUB   = 6'd2  ;
parameter [0:5] OP_MUL   = 6'd3  ;
parameter [0:5] OP_ADDI  = 6'd4  ;
parameter [0:5] OP_LOADI = 6'd5  ;
parameter [0:5] OP_CMP   = 6'd6  ;
parameter [0:5] OP_BNE   = 6'd7  ;
parameter [0:5] OP_HALT  = 6'd63 ;

//=============================================================================
//=========== ALU opcodes =====================================================
//=============================================================================
parameter [0:5] ALU_ADD     = 6'd0 ;
parameter [0:5] ALU_SUB     = 6'd1 ;
parameter [0:5] ALU_MUL     = 6'd2 ;
parameter [0:5] ALU_COMPARE = 6'd3 ;

`endif
