`timescale 1ns/1ps
module tb_scratchpad;
    bit clk, rw_en, rw_write, rd_en;
    bit [10:0] rw_addr, rd_addr;
    bit [31:0] rw_data;
    bit [3:0] rw_mask;
    wire [31:0] a4, b4, a8, b8;
    scratchpad #(.BANKS(4)) four (.rw_out(a4), .rd_out(b4), .*);
    scratchpad #(.BANKS(8)) eight (.rw_out(a8), .rd_out(b8), .*);

    // Independent single-array model. The test never uses bank indices.
    reg [31:0] expected [0:2047];
    integer reads = 0;
    task access_word(input int address, input bit write, input int mask, input int value);
        reg [31:0] byte_mask;
        integer other;
        begin
            // Alternate same-bank and cross-bank accesses. Two reads may share a word.
            other = address ^ ((address & 1) ? 32'h555 : 32'h007);
            if (!write && address % 8 == 0) other = address;
            rw_en = 1;
            rd_en = !write || mask != 15;
            rw_addr = address;
            rd_addr = other;
            rw_write = write;
            rw_mask = mask;
            rw_data = value;
            #5 clk = 1;
            // Change bank and row before sampling to catch a live address mux.
            #1 rw_addr = ~rw_addr;
            rd_addr = ~rd_addr;
            #1;
            if (write) begin
                byte_mask = {{8{mask[3]}}, {8{mask[2]}}, {8{mask[1]}}, {8{mask[0]}}};
                expected[address] = (expected[address] & ~byte_mask) | (value & byte_mask);
            end else begin
                if (a4 !== expected[address] || a8 !== expected[address])
                    $fatal(1, "A port mismatch at word %0d", address);
                reads++;
            end
            if (rd_en) begin
                if (b4 !== expected[other] || b8 !== expected[other])
                    $fatal(1, "B port mismatch at word %0d", other);
                reads++;
            end
            #3 clk = 0;
        end
    endtask

    initial begin
        for (int i = 0; i < 2048; i++) access_word(i, 1, 15, 32'h17293b4d ^ i);
        for (int i = 0; i < 2048; i++) access_word(i, 0, 0, 0);
        // Exercise every byte-enable combination at every word.
        for (int mask = 0; mask < 16; mask++)
            for (int i = 0; i < 2048; i++) begin
                access_word(i, 1, mask, ~expected[i]);
                access_word(i, 0, 0, 0);
            end
        $display("PASS 4 and 8 banks, 2048 words, 16 masks, %0d read comparisons per configuration", reads);
        $finish;
    end
endmodule
