// 测试文件：良好的设计示例
// 用于测试 verilator-lint 技能

`timescale 1ns/1ps

module good_design (
    input wire clk,
    input wire rst_n,
    input wire [7:0] a,
    input wire [7:0] b,
    input wire enable,
    output reg [7:0] out
);

    // 所有信号都有明确的用途和赋值
    reg [7:0] temp_sum;
    reg [7:0] temp_result;

    // 组合逻辑：计算和
    always @(*) begin
        temp_sum = a + b;
    end

    // 时序逻辑：寄存器输出
    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            temp_result <= 8'd0;
            out <= 8'd0;
        end
        else if (enable) begin
            temp_result <= temp_sum;
            out <= temp_result;
        end
        // enable 为低时保持原值，这是明确的设计意图
    end

    // 断言：检查位宽匹配
    // synopsys translate_off
    // synopsys translate_on

endmodule
