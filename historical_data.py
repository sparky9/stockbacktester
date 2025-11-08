import yfinance as yf
import pandas as pd
import os
from datetime import datetime
import time

def download_stock_data(tickers, period="8d", interval="1m", output_folder="stock_data"):
    """
    Download historical stock data for multiple tickers
    
    Parameters:
    - tickers: list of ticker symbols (e.g., ["SHOP.TO", "APM.TO", "CNQ.TO"])
    - period: time period (60d, 1y, 2y, etc.)
    - interval: data interval (1m, 5m, 15m, 30m, 1h, 1d)
    - output_folder: folder to save CSV files
    """
    
    # Create output folder if it doesn't exist
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    successful_downloads = []
    failed_downloads = []
    
    print(f"🚀 Starting batch download for {len(tickers)} tickers...")
    print(f"📊 Period: {period}, Interval: {interval}")
    print(f"📁 Output folder: {output_folder}")
    print("-" * 50)
    
    for i, ticker_symbol in enumerate(tickers, 1):
        try:
            print(f"[{i}/{len(tickers)}] Downloading {ticker_symbol}...", end=" ")
            
            # Create ticker object
            ticker = yf.Ticker(ticker_symbol)
            
            # Download data
            data = ticker.history(period=period, interval=interval)
            
            if data.empty:
                print("❌ No data found")
                failed_downloads.append(f"{ticker_symbol} - No data available")
                continue
            
            # Clean ticker symbol for filename (remove special characters)
            clean_ticker = ticker_symbol.replace(".", "_").replace("-", "_")
            filename = f"{clean_ticker}_{period}_{interval}_data.csv"
            filepath = os.path.join(output_folder, filename)
            
            # Add ticker symbol as a column for easy identification
            data['Ticker'] = ticker_symbol

            # 🚀 Drop dividend/split columns
            data = data.drop(columns=["Dividends", "Stock Splits"], errors="ignore")
            
            # Save to CSV
            data.to_csv(filepath)
            
            print(f"✅ Saved ({len(data)} rows)")
            successful_downloads.append(ticker_symbol)
            
            # Small delay to be respectful to Yahoo Finance
            time.sleep(0.5)
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            failed_downloads.append(f"{ticker_symbol} - {str(e)}")
    
    # Summary report
    print("\n" + "=" * 50)
    print("📈 DOWNLOAD SUMMARY")
    print("=" * 50)
    print(f"✅ Successful: {len(successful_downloads)}")
    print(f"❌ Failed: {len(failed_downloads)}")
    
    if successful_downloads:
        print(f"\n🎉 Successfully downloaded:")
        for ticker in successful_downloads:
            print(f"   • {ticker}")
    
    if failed_downloads:
        print(f"\n⚠️  Failed downloads:")
        for failure in failed_downloads:
            print(f"   • {failure}")
    
    print(f"\n📁 Files saved in: {os.path.abspath(output_folder)}")
    
    return successful_downloads, failed_downloads

# Example usage - replace with your actual tickers
if __name__ == "__main__":
    # Your high-SCTR tickers (add as many as you want!)
  my_tickers = [
      "AAUC.TO",
      "ABRA.TO",
      "ABX.TO",
      "ACQ.TO",
      "AEM.TO",
      "AG.TO",
      "AGI.TO",
      "AII.TO",
      "AMAX.TO",
      "AMD.TO",
      "ANRG.TO",
      "APM.TO",
      "ARA.TO",
      "ARIS.TO",
      "ASM.TO",
      "ATZ.TO",
      "BBD/A.TO",
      "BBD/B.TO",
      "BDGI.TO",
      "BDI.TO",
      "BLDP.TO",
      "BNKU.TO",
      "BNS.TO",
      "BOS.TO",
      "BPF/UN.TO",
      "BTO.TO",
      "CBCX.TO",
      "CCO.TO",
      "CFOU.TO",
      "CG.TO",
      "CGG.TO",
      "CGMU.TO",
      "CGXF.TO",
      "CHE/UN.TO",
      "CLS.TO",
      "CNL.TO",
      "CPH.TO",
      "CS.TO",
      "CURA.TO",
      "DBM.TO",
      "DC/A.TO",
      "DF.TO",
      "DFN.TO",
      "DGS.TO",
      "DIV.TO",
      "DML.TO",
      "DOO.TO",
      "DPM.TO",
      "DRR/U.TO",
      "DSV.TO",
      "DXAU.TO",
      "DXMO.TO",
      "EDR.TO",
      "EDT.TO",
      "EDV.TO",
      "EFL.TO",
      "EFR.TO",
      "EFX.TO",
      "EIF.TO",
      "ELD.TO",
      "ELVA.TO",
      "EQX.TO",
      "ERD.TO",
      "ETHH.TO",
      "ETHH/B.TO",
      "ETHQ.TO",
      "ETHR.TO",
      "ETHX/B.TO",
      "ETHX/U.TO",
      "ETHY.TO",
      "ETHY/B.TO",
      "ETHY/U.TO",
      "FDY.TO",
      "FETH.TO",
      "FFN.TO",
      "FM.TO",
      "FNV.TO",
      "FTG.TO",
      "FVI.TO",
      "FVL.TO",
      "G.TO",
      "GAU.TO",
      "GCG.TO",
      "GCG/A.TO",
      "GDXU.TO",
      "GGD.TO",
      "GLCC.TO",
      "GLDU.TO",
      "GLDX.TO",
      "GLXY.TO",
      "GMIN.TO",
      "GRA.TO",
      "GRGD.TO",
      "GRID.TO",
      "GSY.TO",
      "GURU.TO",
      "HBM.TO",
      "HEP.TO",
      "HGGG.TO",
      "HND.TO",
      "HSLV.TO",
      "HURA.TO",
      "HUT.TO",
      "III.TO",
      "IMG.TO",
      "IMO.TO",
      "IMP.TO",
      "IPO.TO",
      "ITH.TO",
      "JAG.TO",
      "JOY.TO",
      "K.TO",
      "KEC.TO",
      "KITS.TO",
      "KNT.TO",
      "LCFS.TO",
      "LNR.TO",
      "LUG.TO",
      "LUN.TO",
      "MAL.TO",
      "MARI.TO",
      "MAU.TO",
      "MFI.TO",
      "MMP/UN.TO",
      "MOGO.TO",
      "MRE.TO",
      "MSA.TO",
      "MUX.TO",
      "NCP.TO",
      "NEO.TO",
      "NFI.TO",
      "NG.TO",
      "NGD.TO",
      "NGEX.TO",
      "NGT.TO",
      "NUAG.TO",
      "NVDA.TO",
      "NVHE.TO",
      "NXE.TO",
      "OGC.TO",
      "OGD.TO",
      "OGI.TO",
      "OLA.TO",
      "OR.TO",
      "ORA.TO",
      "PAAS.TO",
      "PDN.TO",
      "PET.TO",
      "PIC/A.TO",
      "PLTE.TO",
      "PME.TO",
      "PPTA.TO",
      "PRB.TO",
      "PRU.TO",
      "PRYM.TO",
      "PSD.TO",
      "PXT.TO",
      "QETH/UN.TO",
      "RCG.TO",
      "SAP.TO",
      "SBC.TO",
      "SBI.TO",
      "SCR.TO",
      "SDE.TO",
      "SEA.TO",
      "SHOP.TO",
      "SII.TO",
      "SKE.TO",
      "SLS.TO",
      "SLVU.TO",
      "SSL.TO",
      "SSRM.TO",
      "STGO.TO",
      "SXGC.TO",
      "TBL.TO",
      "TFPM.TO",
      "TH.TO",
      "TKO.TO",
      "TLRY.TO",
      "TNZ.TO",
      "TOT.TO",
      "TRZ.TO",
      "TSND.TO",
      "TVE.TO",
      "TXG.TO",
      "URC.TO",
      "URE.TO",
      "USA.TO",
      "VGZ.TO",
      "VNP.TO",
      "VZLA.TO",
      "WGX.TO",
      "WPM.TO",
      "WRN.TO",
      "XGD.TO",
      "XMA.TO",
      "XTD.TO",
      "ZGD.TO",
      "ZJG.TO"

  ]

    # Download 1 day data for last 145 days
  successful, failed = download_stock_data(
        tickers=my_tickers,
        period="8d",
        interval="1m",
        output_folder="high_sctr_stocks"
    )
    
  print(f"\n🚀 Ready for DeepAgent analysis!")