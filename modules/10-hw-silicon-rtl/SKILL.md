---
name: linix-10-hw-silicon-rtl
description: "SystemVerilog/Chisel ile sentezlenebilir RTL geliştirme, Verilator/SymbiYosys formal doğrulama ve açık PDK ile RTL-to-GDSII fiziksel tasarım uygulama kılavuzu."
---

# Operasyonel Beceri: Silikon, VLSI ve Bilgisayar Mimarisi (HW-10)

Bu beceri; ISA/mikro-mimari sözleşmesinden sentezlenebilir RTL kodlamasına, SVA formal kanıtına ve açık PDK (`SKY130`, `GF180MCU`, `IHP SG13G2`) ile GDSII üretimine uzanan deterministik silikon geliştirme adımlarını tanımlar.

## Adım 1: Mikro-Mimari ve Arayüz Sözleşmesini Sabitle

RTL yazmadan önce modül sınırını ve donanım-yazılım sözleşmesini kesinleştir:

1. **ISA ve Yazmaç Haritası:** Bellek eşlemeli kontrol/durum yazmaçlarını (CSR / MMIO) adres ofseti, bit alanı, erişim tipi (`RW`, `RO`, `W1C`) ve sıfırlama değeriyle tanımla; `HW-11` firmware katmanına tek doğruluk kaynağı olarak aktar.
2. **El Sıkışma (Handshake) Kuralı:** `AXI4` veya `valid/ready` akışında kombinasyonel döngüyü önlemek için `valid` sinyali hiçbir zaman aynı çevrimdeki `ready` sinyaline bağımlı üretilmez.
3. **Saat ve Sıfırlama Topolojisi:** Her saat bölgesini (`clk_core`, `clk_mem`, `clk_io`) açıkça adlandır; asenkron sıfırlama girişlerini hedef saat bölgesinde 2-FF sıfırlama köprüsüyle senkron bırak.

## Adım 2: Sentezlenebilir RTL ve Gömülü SVA Şablonu

Ardışıl mantıkta yalnızca `always_ff` (`<=`), kombinasyonel mantıkta `always_comb` (`=`) kullan; her kontrol/boru hattı modülüne formal el sıkışma kanıtlarını doğrudan göm:

```systemverilog
`default_nettype none
module axis_skid_stage #(parameter int DATA_W = 32) (
    input  wire              clk,
    input  wire              rst_n,
    input  wire              s_valid,
    output logic             s_ready,
    input  wire [DATA_W-1:0] s_data,
    output logic             m_valid,
    input  wire              m_ready,
    output logic [DATA_W-1:0] m_data
);
    always_ff @(posedge clk) begin
        if (!rst_n) begin
            m_valid <= 1'b0;
            m_data  <= '0;
        end else if (s_ready) begin
            m_valid <= s_valid;
            if (s_valid) m_data <= s_data;
        end
    end
    always_comb s_ready = !m_valid || m_ready;

`ifdef FORMAL
    logic f_past_valid = 1'b0;
    always_ff @(posedge clk) f_past_valid <= 1'b1;
    always_comb if (!f_past_valid) assume (!rst_n);
    always_ff @(posedge clk) begin
        if (f_past_valid && $past(rst_n) && rst_n) begin
            if ($past(m_valid && !m_ready)) begin
                assert (m_valid);
                assert ($stable(m_data));
            end
            cover (s_valid && s_ready && m_valid && m_ready);
        end
    end
`endif
endmodule
`default_nettype wire
```

## Adım 3: `SymbiYosys` Formal Doğrulama, CDC ve LEC

Her RTL bloğu için BMC, tümevarım (`prove`) ve erişilebilirlik (`cover`) modlarını koşturan deterministik bir `formal.sby` görevi tanımla:

```ini
[tasks]
prove
cover

[options]
prove: mode prove
prove: depth 24
cover: mode cover
cover: depth 24

[engines]
smtbmc bitwuzla

[script]
read -formal axis_skid_stage.sv
prep -top axis_skid_stage

[files]
rtl/axis_skid_stage.sv
```

- **CDC Denetimi:** Saat bölgesi sınırlarında çok bitli verilerin yalnızca Gray kodlu işaretçilerle (asenkron FIFO) geçtiğini doğrula.
- **LEC Denetimi:** Optimizasyon sonrası RTL ile kapı seviyesi netlist arasında `eqy` mantıksal eşdeğerlik kanıtı al.

## Adım 4: Açık EDA ile Sentez, STA ve RTL-to-GDSII Akışı

1. **Mantık Sentezi (`Yosys`):** Hedef PDK `.lib` dosyasına göre teknoloji eşlemesi yap; hücre sayısını, alanı ve en uzun kombinasyonel mantık derinliğini kontrol et.
2. **Statik Zamanlama (`OpenSTA`):** `.sdc` kısıtlarıyla `ss` (yavaş-sıcak) köşede kurulum (`setup`) ve `ff` (hızlı-soğuk) köşede tutma (`hold`) marjlarını (`WNS >= 0`, `TNS == 0`) doğrula.
3. **Fiziksel Tasarım (`OpenROAD` / `OpenLane 2`):** Floorplan -> PDN -> Global/Detaylı Yerleştirme -> Saat Ağacı Sentezi (CTS) -> Yönlendirme -> Anten/Dolgu adımlarını koştur.
4. **Tape-Out Sign-Off:** Parazitik RC çıkarımı (PEX) sonrası STA'yı tekrarla; `Magic` ve `KLayout` DRC ile `Netgen` LVS kontrollerini sıfır ihlalle kapat.

## Deterministik Kontrol Listesi

- [ ] Modül portları, bit genişlikleri ve CSR yazmaç haritası mimari sözleşmeyle birebir uyumlu.
- [ ] `verilator --lint-only -Wall` sıfır uyarı verdi; örtük ağ ve istenmeyen `latch` yok.
- [ ] `SymbiYosys` `prove` ve `cover` hedefleri tüm el sıkışma ve kontrol bloklarında geçti.
- [ ] CDC sınırlarında ham çok-bitli geçiş yok; tüm senkronizatörler izole modülde toplandı.
- [ ] Hedef frekansta `WNS >= 0`, `TNS == 0`, DRC `0` ihlal ve LVS netlist eşleşmesi tam.

## Doğrulama Komutları

```bash
verilator --lint-only -Wall rtl/*.sv
sby -f formal.sby
yosys -p "read_verilog -sv rtl/*.sv; hierarchy -auto-top; proc; opt; check -assert; stat"
sta scripts/sta_signoff.tcl
klayout -b -r scripts/drc_check.lydrc -rd input=build/final.gds
```
