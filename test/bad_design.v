// 测试文件：包含一些故意错误和警告
// 用于测试 verilator-lint 技能

module bad_design (
    input wire clk,
    input wire rst_n,
    input wire [7:0] a,
    input wire [7:0] b,
    output reg [7:0] out
);

    // 警告 1: 未使用的信号
    reg [7:0] unused_reg;

    // 警告 2: 位宽不匹配（截断）
    reg [3:0] small_reg;

    // 错误 1: 未驱动的 output
    // output reg [7:0] out;  // out 没有赋值

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            out <= 8'd0;
            small_reg <= 4'd0;
        end
        else begin
            // 警告：位宽截断 (8 位 -> 4 位)
            small_reg <= a + b;

            // 警告：与常量比较（可能是死代码）
            if (a == 8'hFF) begin
                out <= a;
            end
            // 缺少 else 分支，out 可能保持原值
        end
    end

    // 未使用的寄存器
    always @(posedge clk) begin
        unused_reg <= unused_reg + 1'b1;
    end

endmodule
