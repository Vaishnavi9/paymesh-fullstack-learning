import { useEffect, useState } from "react";
import type { Merchant, MerchantStatus } from "../types";
import { MerchantTable } from "./MerchantTable";
import { fetchMerchants } from "../api/merchantApi";

type MerchantListProps = {
  status: MerchantStatus;
};

export function MerchantList(props: MerchantListProps) {
  const [merchants, setMerchants] = useState<Merchant[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [hasLoaded, setHasLoaded] = useState(false);
  const [reloadCount, setReloadCount] = useState(0);

  useEffect(() => {
    let isCurrent = false;
    console.log("Effect ran for: ", props.status);
    async function loadMerchants() {
      console.log(props.status);
      setIsLoading(true);
      setError(null);
      try {
        console.log("Before request");
        const result = await fetchMerchants(props.status);
        if (props.status === "ACTIVE") {
          await new Promise<void>((resolve) => setTimeout(resolve, 3000));
        }
        console.log("Response received");
        if (isCurrent) {
          setMerchants(result.items);
          setHasLoaded(true);
        }
      } catch {
        setError("Could not load merchants. Please try again.");
      } finally {
        setIsLoading(false);
      }
    }
    loadMerchants();
    console.log("Effect continues");
    return () => {
      isCurrent = true;
      console.log("Cleanup for: ", props.status);
    };
  }, [props.status, reloadCount]);

  async function handleLoad() {
    setReloadCount((current) => current + 1);
  }

  return (
    <div>
      <p>Reload count: {reloadCount}</p>
      <button type="button" onClick={handleLoad} disabled={isLoading}>
        {isLoading ? "Loading merchants" : "Load merchants"}
      </button>
      {error !== null && <p role="alert">{error}</p>}
      {merchants.length > 0 && <MerchantTable merchants={merchants} />}
      {hasLoaded && !isLoading && error === null && merchants.length === 0 && (
        <p>No merchants found.</p>
      )}
    </div>
  );
}
