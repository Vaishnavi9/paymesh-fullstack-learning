import Typography from "@mui/material/Typography";
import type { MerchantPage } from "../src/features/merchants/types";
import {
  Table,
  TableHead,
  TableBody,
  TableRow,
  TableCell,
} from "@mui/material";
import { fetchMerchantPage } from "../src/features/merchants/api/merchantPageApi";
import { useEffect, useState } from "react";

export default function MerchantPaginationPractice() {
  const [pageNumber, setPageNumber] = useState(0);
  const [pageSize, setPageSize] = useState(3);
  const [result, setResult] = useState<MerchantPage | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let isCurrent = true;

    async function loadMerchants() {
      setIsLoading(true);
      setError(null);

      try {
        const data = await fetchMerchantPage("ACTIVE", pageNumber, pageSize);

        if (isCurrent) {
          setResult(data);
        }
      } catch {
        if (isCurrent) {
          setError("Could not load merchants. Please try again.");
        }
      } finally {
        if (isCurrent) {
          setIsLoading(false);
        }
      }
    }

    loadMerchants();

    return () => {
      isCurrent = false;
    };
  }, [pageNumber, pageSize]);

  return (
    <>
      <Typography variant="h5" component="h1">
        Merchant Directory
      </Typography>

      <label htmlFor="page-size">Rows per page</label>
      <select
        id="page-size"
        value={pageSize}
        onChange={(event) => {
          setPageSize(Number(event.target.value));
          setPageNumber(0);
        }}
      >
        <option value={3}>3</option>
        <option value={10}>10</option>
        <option value={20}>20</option>
      </select>

      {isLoading && <p role="status">Loading merchants..</p>}
      {error !== null && <p role="alert">{error}</p>}

      <Table aria-label="Merchant Directory">
        <TableHead>
          <TableRow>
            <TableCell scope="col">Id</TableCell>
            <TableCell scope="col">Name</TableCell>
            <TableCell scope="col">Status</TableCell>
          </TableRow>
        </TableHead>

        <TableBody>
          {result?.content.map((merchant) => (
            <TableRow key={merchant.merchantId}>
              <TableCell>{merchant.merchantId}</TableCell>
              <TableCell>{merchant.displayName}</TableCell>
              <TableCell>{merchant.status}</TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>

      <p>Page {pageNumber + 1}</p>

      <button
        type="button"
        disabled={isLoading || pageNumber === 0}
        onClick={() => setPageNumber((current) => Math.max(0, current - 1))}
      >
        Previous
      </button>
      <button
        type="button"
        disabled={isLoading || result == null || result.last}
        onClick={() => setPageNumber((current) => current + 1)}
      >
        Next
      </button>
      <button
        type="button"
        disabled={isLoading || result === null || result.last}
        onClick={() => {
          if (result !== null) {
            setPageNumber(Math.max(0, result.totalPages - 1));
          }
        }}
      >
        Last
      </button>
    </>
  );
}
