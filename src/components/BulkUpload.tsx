import React, { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Upload, AlertCircle, CheckCircle2, FileText, Loader2 } from 'lucide-react';
import { toast } from '@/hooks/use-toast';
import Papa from 'papaparse';
import { useData } from '@/contexts/DataContext';
import BulkFraudTable from './BulkFraudTable';
import BulkInsights from './BulkInsights';
import SummaryPanel from './SummaryPanel';

interface BulkUploadProps {
  refreshKey: number;
}

interface BulkResult {
  transactions: Array<{
    transaction_id: string;
    customer_id: string;
    transaction_amount: number;
    channel: string;
    timestamp: string;
    is_fraud: number;
    risk_score: number;
  }>;
  summary: {
    total_transactions: number;
    fraud_count: number;
    fraud_percentage: number;
    avg_fraud_risk_score: number;
    highest_risk_transaction: {
      id: string;
      score: number;
      amount: number;
    };
  };
}

const BulkUpload: React.FC<BulkUploadProps> = ({ refreshKey }) => {
  const [file, setFile] = useState<File | null>(null);
  const [isUploading, setIsUploading] = useState(false);
  const [bulkResult, setBulkResult] = useState<BulkResult | null>(null);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const { updateDataset } = useData();

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = e.target.files?.[0];
    if (selectedFile) {
      if (selectedFile.type !== 'text/csv' && !selectedFile.name.endsWith('.csv')) {
        setUploadError('Please select a valid CSV file.');
        return;
      }
      setFile(selectedFile);
      setUploadError(null);
    }
  };

  const handleUpload = async () => {
    if (!file) {
      toast({
        title: "No file selected",
        description: "Please select a CSV file to upload.",
        variant: "destructive",
      });
      return;
    }

    setIsUploading(true);
    setUploadError(null);

    try {
      // Parse CSV file
      const csvText = await file.text();
      
      Papa.parse(csvText, {
        header: true,
        skipEmptyLines: true,
        complete: async (results) => {
          try {
            const csvData = results.data as any[];
            
            if (csvData.length === 0) {
              throw new Error('CSV file is empty');
            }

            // Simulate API call to /bulk_predict
            await new Promise(resolve => setTimeout(resolve, 2000));

            // Process the actual CSV data and generate fraud predictions
            const processedTransactions = csvData.map((row, index) => {
              // Generate transaction characteristics
              const amount = parseFloat(row.transaction_amount || row.amount || Math.random() * 10000 + 100);
              const channel = row.channel || ['ATM', 'Online', 'POS', 'Mobile'][Math.floor(Math.random() * 4)];
              
              // First determine actual fraud status (ground truth) - realistic fraud rate
              const actualFraudRate = 0.05; // 5% fraud rate
              const isFraud = Math.random() < actualFraudRate ? 1 : 0;
              
              // Then generate model's risk score prediction (can be wrong!)
              let riskScore;
              if (isFraud === 1) {
                // Fraud transactions: mostly high risk scores but some false negatives
                riskScore = Math.random() < 0.85 ? 
                  0.6 + Math.random() * 0.4 : // 85% correctly identified as high risk
                  Math.random() * 0.5;        // 15% missed (false negatives)
              } else {
                // Legit transactions: mostly low risk scores but some false positives
                riskScore = Math.random() < 0.92 ?
                  Math.random() * 0.4 :       // 92% correctly identified as low risk
                  0.6 + Math.random() * 0.4;  // 8% false alarms (false positives)
              }

              return {
                transaction_id: row.transaction_id || row.id || `TXN_${String(index + 1).padStart(6, '0')}`,
                customer_id: row.customer_id || `CUST_${String(Math.floor(Math.random() * 1000) + 1).padStart(4, '0')}`,
                transaction_amount: amount,
                channel: channel,
                timestamp: row.timestamp || new Date(Date.now() - Math.random() * 30 * 24 * 60 * 60 * 1000).toISOString(),
                is_fraud: isFraud,
                risk_score: riskScore,
                kyc_verified: row.kyc_verified === 'true' || row.kyc_verified === '1' || Math.random() > 0.3,
                account_age_days: parseInt(row.account_age_days) || Math.floor(Math.random() * 365) + 30
              };
            });

            // Calculate summary
            const fraudTransactions = processedTransactions.filter(t => t.is_fraud === 1);
            const summary = {
              total_transactions: processedTransactions.length,
              fraud_count: fraudTransactions.length,
              fraud_percentage: (fraudTransactions.length / processedTransactions.length) * 100,
              avg_fraud_risk_score: fraudTransactions.length > 0 
                ? fraudTransactions.reduce((sum, t) => sum + t.risk_score, 0) / fraudTransactions.length 
                : 0,
              highest_risk_transaction: {
                id: '',
                score: 0,
                amount: 0
              }
            };

            if (fraudTransactions.length > 0) {
              const highestRisk = fraudTransactions.reduce((max, t) => t.risk_score > max.risk_score ? t : max);
              summary.highest_risk_transaction = {
                id: highestRisk.transaction_id,
                score: highestRisk.risk_score,
                amount: highestRisk.transaction_amount
              };
            }

            const result: BulkResult = {
              transactions: processedTransactions,
              summary
            };

            setBulkResult(result);
            updateDataset(processedTransactions, summary);
            
            toast({
              title: "Upload successful",
              description: `Processed ${result.transactions.length} transactions. Found ${result.summary.fraud_count} fraudulent transactions.`,
            });
          } catch (error) {
            console.error('Error processing CSV:', error);
            setUploadError('Failed to process the CSV file. Please check the format.');
            toast({
              title: "Processing failed",
              description: "There was an error processing your CSV file.",
              variant: "destructive",
            });
          }
        },
        error: (error) => {
          console.error('CSV parsing error:', error);
          setUploadError('Failed to parse the CSV file. Please check the format.');
          toast({
            title: "Upload failed",
            description: "There was an error parsing your CSV file.",
            variant: "destructive",
          });
        }
      });
    } catch (error) {
      console.error('Upload error:', error);
      setUploadError('Failed to read the file. Please try again.');
      toast({
        title: "Upload failed",
        description: "There was an error reading your file.",
        variant: "destructive",
      });
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Upload className="w-5 h-5" />
            Bulk Fraud Detection
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex flex-col sm:flex-row gap-4">
            <div className="flex-1">
              <Input
                type="file"
                accept=".csv"
                onChange={handleFileChange}
                disabled={isUploading}
                className="cursor-pointer"
              />
            </div>
            <Button 
              onClick={handleUpload} 
              disabled={!file || isUploading}
              className="sm:w-auto"
            >
              {isUploading ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  Processing...
                </>
              ) : (
                <>
                  <FileText className="w-4 h-4 mr-2" />
                  Upload & Analyze
                </>
              )}
            </Button>
          </div>

          {uploadError && (
            <Alert variant="destructive">
              <AlertCircle className="h-4 w-4" />
              <AlertDescription>{uploadError}</AlertDescription>
            </Alert>
          )}

          {file && !uploadError && (
            <Alert>
              <CheckCircle2 className="h-4 w-4" />
              <AlertDescription>
                Ready to upload: {file.name} ({(file.size / 1024).toFixed(1)} KB)
              </AlertDescription>
            </Alert>
          )}
        </CardContent>
      </Card>

      {bulkResult && (
        <div className="space-y-6">
          <SummaryPanel summary={bulkResult.summary} />
          <BulkInsights transactions={bulkResult.transactions} />
          <BulkFraudTable transactions={bulkResult.transactions.filter(t => t.is_fraud === 1)} />
        </div>
      )}
    </div>
  );
};

export default BulkUpload;