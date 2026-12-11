// Synchronous FIFO with valid/ready handshakes on both sides.
//
// Write side (s_*): data is stored when s_valid && s_ready.
// Read side  (m_*): data is taken  when m_valid && m_ready.
// "First-word fall-through": m_data already shows the oldest entry
// whenever m_valid is high, so no extra read cycle is needed.
//
// Pointers are one bit wider than the address. When the address bits are
// equal, the extra (top) bit tells full from empty:
//   same top bit      -> empty
//   different top bit -> full (the write pointer has lapped the read pointer)
module sync_fifo #(
    parameter int WIDTH = 32,
    parameter int DEPTH = 16             // must be a power of 2
) (
    input  logic                     clk,
    input  logic                     rst_n,

    // write side
    input  logic                     s_valid,
    output logic                     s_ready,
    input  logic [WIDTH-1:0]         s_data,

    // read side
    output logic                     m_valid,
    input  logic                     m_ready,
    output logic [WIDTH-1:0]         m_data,

    output logic [$clog2(DEPTH):0]   count
);
    localparam int AW = $clog2(DEPTH);

    logic [WIDTH-1:0] mem [DEPTH];
    logic [AW:0]      wr_ptr, rd_ptr;

    wire push = s_valid && s_ready;
    wire pop  = m_valid && m_ready;

    assign count   = wr_ptr - rd_ptr;
    assign s_ready = (count != DEPTH);   // not full
    assign m_valid = (count != 0);       // not empty
    assign m_data  = mem[rd_ptr[AW-1:0]];

    always_ff @(posedge clk) begin
        if (!rst_n) begin
            wr_ptr <= '0;
            rd_ptr <= '0;
        end else begin
            if (push) begin
                mem[wr_ptr[AW-1:0]] <= s_data;
                wr_ptr <= wr_ptr + 1'b1;
            end
            if (pop)
                rd_ptr <= rd_ptr + 1'b1;
        end
    end

`ifdef FORMAL
    // ---------------------------------------------------------------
    // Formal properties: SymbiYosys proves these hold in EVERY possible
    // sequence of inputs, not just the ones a testbench happens to try.
    // ---------------------------------------------------------------
    logic f_past_valid = 1'b0;
    always_ff @(posedge clk) f_past_valid <= 1'b1;

    // Start in reset.
    always_comb if (!f_past_valid) assume (!rst_n);

    always_ff @(posedge clk) begin
        if (f_past_valid && rst_n) begin
            // 1. Never holds more than DEPTH entries (no overflow).
            assert (count <= DEPTH);
            // 2. Flags always agree with the count.
            assert (s_ready == (count != DEPTH));
            assert (m_valid == (count != 0));
        end

        if (f_past_valid && $past(rst_n) && rst_n) begin
            // 3. Count changes by exactly what was pushed/popped.
            if ($past(push) && !$past(pop)) assert (count == $past(count) + 1);
            if (!$past(push) && $past(pop)) assert (count == $past(count) - 1);
            if ($past(push) == $past(pop))  assert (count == $past(count));
            // 4. Never pops when empty (no underflow).
            if ($past(count) == 0) assert (!$past(pop));
        end

        if (f_past_valid && !$past(rst_n))
            assert (count == 0);   // reset empties the FIFO
    end

    // Cover: prove the FIFO can actually become full (not just "never fails").
    always_ff @(posedge clk) if (rst_n) cover (count == DEPTH);
`endif
endmodule
