import { useState } from "react";

export default function RefreshButton() {
  const [refreshCount, setRefreshCount] = useState(0);

  function handleRefresh() {}

  return (
    <button type="button" onClick={handleRefresh}>
      RefreshPayments
    </button>
  );
}
