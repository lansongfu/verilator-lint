// 顶层模块示例
// 用于测试 filelist 功能

`timescale 1ns/1ps

module top_module (
    input wire clk,
    input wire rst_n,
    input wire [7:0] a,
    input wire [7:0] b,
    input wire [1:0] sel,
    output wire [7:0] result
);

    wire [7:0] good_out;
    wire [7:0] bad_out;

    // 实例化良好设计模块
    good_design u_good (
        .clk(clk),
        .rst_n(rst_n),
        .a(a),
        .b(b),
        .enable(sel[0]),
        .out(good_out)
    );

    // 实例化有问题设计模块
    bad_design u_bad (
        .clk(clk),
        .rst_n(rst_n),
        .a(a),
        .b(b),
        .out(bad_out)
    );

    // 输出选择
    assign result = (sel[1]) ? good_out : bad_out;

endmodule
