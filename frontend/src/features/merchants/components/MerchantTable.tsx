import type { Merchant } from "../types";
import "./MerchantTable.css";

type MerchantTableProps = {
  merchants: Merchant[];
};

export function MerchantTable(props: MerchantTableProps) {
  return (
    <div className="merchant-table-container">
      <table className="merchant-table">
        <caption>Merchant directory</caption>
        <thead>
          <tr>
            <th scope="col">Name</th>
            <th scope="col">Status</th>
          </tr>
        </thead>
        <tbody>
          {props.merchants.map((merchant) => (
            <tr key={merchant.merchantId}>
              <td className="merchant-name">{merchant.displayName}</td>
              <td>{merchant.status}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
