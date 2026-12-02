`timescale 1ns/1ps

module cla_4_bit(a, b, c_in, s_, c_out_);
    input [3:0] a,b;
    input c_in;
    output [3:0] s_;
    output c_out_;

    wire [3:0] p,g;
    wire c1,c2,c3;

    assign p = a^b;
    assign g = a&b;

    assign c1 = g[0] | (p[0] & c_in);
    assign c2 = g[1] | (p[1] & (g[0] | (p[0]&c_in)));
    assign c3 = g[2] | (p[2] & (g[1] | (p[1] & (g[0] | (p[0]&c_in)))));
    assign c_out_ = g[3] | (p[3] & (g[2] | (p[2] & (g[1] | (p[1] & (g[0] | (p[0]&c_in)))))));

    assign s_ = p ^ {c3, c2, c1, c_in};

endmodule

module adder_4_bit(clk, rst, a_, b_, c_in_, s, c_out, pmod_s, pmod_cout);

input clk, rst, c_in_;
input [3:0] a_, b_;
output reg [3:0] s;
output reg c_out;
output [3:0] pmod_s;
output pmod_cout;

reg [3:0] a,b;
reg c_in;
wire [3:0] s_;
wire c_out_;

assign pmod_s = s;
assign pmod_cout = c_out;

cla_4_bit A1(a, b, c_in, s_, c_out_);

always @(posedge clk or posedge rst)
begin
    if (rst) 
    begin
        a <= 4'b0000;
        b <= 4'b0000;
        c_in <= 1'b0;

        s <= 4'b0000;
        c_out <= 1'b0;
    end
    else
    begin
        a <= a_;
        b <= b_;
        c_in <= c_in_;

        s <= s_;
        c_out <= c_out_;
    end
end

endmodule

module adder_8_bit(clk, rst, a1_, a2_, b1_, b2_, simd_mode, c_in_, s1, s2, c_out1, c_out2, pmod_s1, pmod_cout1, pmod_cout2);
    input clk, rst, c_in_, simd_mode;
    input [3:0] a1_, a2_, b1_, b2_;
    output reg [3:0] s1, s2;
    output reg c_out1, c_out2;
    output [3:0] pmod_s1;
    output pmod_cout1, pmod_cout2;

    reg [3:0] a1, a2, b1, b2;
    reg c_in1, simd_mode_reg;
    wire [3:0] s1_, s2_;
    wire c_in2, c_out1_, c_out2_;

    assign pmod_s1 = s1;
    assign pmod_cout1 = c_out1;
    assign pmod_cout2 = c_out2;

    cla_4_bit A1(a1, b1, c_in1, s1_, c_out1_);
    
    assign c_in2 = c_out1_ & ~simd_mode_reg;
    cla_4_bit A2(a2, b2, c_in2, s2_, c_out2_);

    always @(posedge clk or posedge rst)
    begin
        if (rst)
        begin
            simd_mode_reg <= 1'b0;

            a1 <= 4'b0000;
            a2 <= 4'b0000;
            b1 <= 4'b0000;
            b2 <= 4'b0000;

            c_in1 <= 1'b0;

            s1 <= 4'b0000;
            s2 <= 4'b0000;

            c_out1 <= 1'b0;
            c_out2 <= 1'b0;
        end
        else
        begin
            simd_mode_reg <= simd_mode;

            a1 <= a1_;
            a2 <= a2_;
            b1 <= b1_;
            b2 <= b2_;

            c_in1 <= c_in_;

            s1 <= s1_;
            s2 <= s2_;
            c_out1 <= c_out1_;
            c_out2 <= c_out2_;
        end
    end

endmodule
