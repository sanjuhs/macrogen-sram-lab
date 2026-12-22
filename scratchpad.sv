`default_nettype none
// 8 KiB scratchpad. Each accepted read returns one word after the rising edge.
// No memory initialization. Avoid a read and write to the same word on one edge.
module scratchpad #(parameter integer BANKS = 4) (
    input  wire        clk,
    input  wire        rw_en, rw_write,
    input  wire [10:0] rw_addr,
    input  wire [31:0] rw_data,
    input  wire [3:0]  rw_mask,
    output wire [31:0] rw_out,
    input  wire        rd_en,
    input  wire [10:0] rd_addr,
    output wire [31:0] rd_out
);
    localparam integer SELECT = $clog2(BANKS);
    localparam integer ROW = 11 - SELECT;
    localparam integer DEPTH = 2048 / BANKS;
    if (BANKS != 4 && BANKS != 8) begin : invalid_bank_count
        initial $fatal(1, "Choose four or eight banks");
    end

    wire [SELECT-1:0] rw_bank = rw_addr[10:ROW];
    wire [SELECT-1:0] rd_bank = rd_addr[10:ROW];
    wire [31:0] a [0:BANKS-1], b [0:BANKS-1];
    reg [SELECT-1:0] select_a, select_b;
    always @(posedge clk) begin
        if (rw_en && !rw_write) select_a <= rw_bank;
        if (rd_en) select_b <= rd_bank;
    end
    assign rw_out = a[select_a];
    assign rd_out = b[select_b];

    for (genvar bank = 0; bank < BANKS; bank++) begin : banks
        reg [31:0] words [0:DEPTH-1];
        reg [31:0] qa, qb;
        assign a[bank] = qa;
        assign b[bank] = qb;
        always @(posedge clk) begin
            if (rw_en && rw_bank == bank) begin
                if (!rw_write) qa <= words[rw_addr[ROW-1:0]];
                else for (integer byte_id = 0; byte_id < 4; byte_id++)
                    if (rw_mask[byte_id])
                        words[rw_addr[ROW-1:0]][byte_id*8 +: 8] <= rw_data[byte_id*8 +: 8];
            end
            if (rd_en && rd_bank == bank) qb <= words[rd_addr[ROW-1:0]];
        end
    end
endmodule
`default_nettype wire
