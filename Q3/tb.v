`timescale 1ns/1ps

module adder_4_bit_tb;
    reg clk,rst;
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
        $dumpfile("adder_4_bit.vcd");
        $dumpvars(0, adder_4_bit_tb);

        // Init inputs (active-high rst)
        clk = 1'b1;
        rst = 1'b1;
        a_ = 4'b0000;
        b_ = 4'b0000;
        c_in_ = 1'b0;

        #5 rst = 1'b0;
        #5120 $finish;
    end

    always #5 clk = ~clk;
    always #10 a_[0] = ~a_[0];
    always #20 a_[1] = ~a_[1];
    always #40 a_[2] = ~a_[2];
    always #80 a_[3] = ~a_[3];
    always #160 b_[0] = ~b_[0];
    always #320 b_[1] = ~b_[1];
    always #640 b_[2] = ~b_[2];
    always #1280 b_[3] = ~b_[3];
    always #2560 c_in_ = ~c_in_;

    initial $monitor("time=%0t\t, rst=%b, a_=%b, b_=%b, c_in=%b, s=%b, c_out=%b",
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
        $dumpfile("adder_8_bit.vcd");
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
        #2621440 $finish;
    end

    always #5 clk = ~clk;
    always #10 a1_[0] = ~a1_[0];
    always #20 a1_[1] = ~a1_[1];
    always #40 a1_[2] = ~a1_[2];
    always #80 a1_[3] = ~a1_[3];
    always #160 a2_[0] = ~a2_[0];
    always #320 a2_[1] = ~a2_[1];
    always #640 a2_[2] = ~a2_[2];
    always #1280 a2_[3] = ~a2_[3];

    always #2560 b1_[0] = ~b1_[0];
    always #5120 b1_[1] = ~b1_[1];
    always #10240 b1_[2] = ~b1_[2];
    always #20480 b1_[3] = ~b1_[3];
    always #40960 b2_[0] = ~b2_[0];
    always #81920 b2_[1] = ~b2_[1];
    always #163840 b2_[2] = ~b2_[2];
    always #327680 b2_[3] = ~b2_[3];

    always #655360 c_in_ = ~c_in_;
    always #1310720 simd_mode = ~simd_mode;

    initial $monitor("time=%0t\t, rst=%b, simd_mode=%b, a1_=%b, b1_=%b, a2_ = %b, b2_=%b, c_in=%b, s1=%b, s2=%b, c_out1=%b, c_out2=%b",
                     $time, rst, simd_mode, a1_, b1_, a2_, b2_, c_in_, s1, s2, c_out1, c_out2);

endmodule
