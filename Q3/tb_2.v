`timescale 1ns/1ps

module adder_4_bit_tb;
    reg clk, rst;
    reg c_in_;
    wire c_out, pmod_cout;

    reg [3:0] a_, b_;
    wire [3:0] s, pmod_s;

    adder_4_bit uut (
        .clk(clk),
        .rst(rst),
        .a_(a_),
        .b_(b_),
        .c_in_(c_in_),
        .s(s),
        .c_out(c_out),
        .pmod_s(pmod_s),
        .pmod_cout(pmod_cout)
    );

    initial begin
        $dumpfile("adder_4_bit_2.vcd");
        $dumpvars(0, adder_4_bit_tb);

        // Init inputs (active-high rst)
        clk = 1'b1;
        rst = 1'b1;
        a_ = 4'b0000;
        b_ = 4'b0000;
        c_in_ = 1'b0;

        #5 rst = 1'b0;
        #10 a_ = 4'b0101; b_ = 4'b0011; c_in_ = 1'b0;
        #10 a_ = 4'b1111; b_ = 4'b0000; c_in_ = 1'b1;
        #10 a_ = 4'b1010; b_ = 4'b0110; c_in_ = 1'b1;
        #10 a_ = 4'b0111; b_ = 4'b0100; c_in_ = 1'b0;
        #10 a_ = 4'b1101; b_ = 4'b1011; c_in_ = 1'b1;
        #20 $finish;
    end

    always #5 clk = ~clk;

    always @(posedge clk) $strobe("4bit | time=%0t\t, rst=%b, a_=%b, b_=%b, c_in=%b, s=%b, c_out=%b",
                                  $time, rst, a_, b_, c_in_, s, c_out);

endmodule

module adder_8_bit_tb;
    reg clk, rst, simd_mode;
    reg c_in_;
    wire c_out1, c_out2, pmod_cout1, pmod_cout2;

    reg [3:0] a1_, a2_, b1_, b2_;
    wire [3:0] s1, s2, pmod_s1;

    adder_8_bit uut (
        .clk(clk),
        .rst(rst),
        .simd_mode(simd_mode),
        .a1_(a1_),
        .a2_(a2_),
        .b1_(b1_),
        .b2_(b2_),
        .c_in_(c_in_),
        .s1(s1),
        .s2(s2),
        .c_out1(c_out1),
        .c_out2(c_out2),
        .pmod_s1(pmod_s1),
        .pmod_cout1(pmod_cout1),
        .pmod_cout2(pmod_cout2)
    );

    initial begin
        $dumpfile("adder_8_bit_2.vcd");
        $dumpvars(0, adder_8_bit_tb);

        // Init inputs (active-high rst)
        clk = 1'b1;
        rst = 1'b1;
        simd_mode = 1'b0;
        a1_ = 4'b0000;
        a2_ = 4'b0000;
        b1_ = 4'b0000;
        b2_ = 4'b0000;
        c_in_ = 1'b0;

        #5 rst = 1'b0;
        #10 simd_mode = 1'b0; a1_ = 4'b1111; b1_ = 4'b0000; a2_ = 4'b1111; b2_ = 4'b0000; c_in_ = 1'b1;
        #10 simd_mode = 1'b0; a1_ = 4'b1001; b1_ = 4'b1000; a2_ = 4'b0101; b2_ = 4'b0010; c_in_ = 1'b0;
        #10 simd_mode = 1'b1; a1_ = 4'b1111; b1_ = 4'b0001; a2_ = 4'b0010; b2_ = 4'b0011; c_in_ = 1'b0;
        #10 simd_mode = 1'b1; a1_ = 4'b0110; b1_ = 4'b0101; a2_ = 4'b1100; b2_ = 4'b1010; c_in_ = 1'b1;
        #10 simd_mode = 1'b0; a1_ = 4'b1101; b1_ = 4'b0111; a2_ = 4'b1011; b2_ = 4'b0100; c_in_ = 1'b1;
        #20 $finish;
    end

    always #5 clk = ~clk;

    always @(posedge clk) $strobe("8bit | time=%0t\t, rst=%b, simd_mode=%b, a1_=%b, b1_=%b, a2_=%b, b2_=%b, c_in=%b, s1=%b, s2=%b, c_out1=%b, c_out2=%b",
                                  $time, rst, simd_mode, a1_, b1_, a2_, b2_, c_in_, s1, s2, c_out1, c_out2);

endmodule
