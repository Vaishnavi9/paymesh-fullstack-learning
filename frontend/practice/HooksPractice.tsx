import { useRef, useState } from "react";
import useInputFocus from "./useInputFocus";

export default function HooksPractice() {
  const inputRef = useInputFocus();
  const classInputRef = useInputFocus();
  const [showInput, setShowInput] = useState(true);
  const focusCountRef = useRef(0);

  console.log("HooksPractice rendered");

  return (
    <div>
      <h2>Hooks practice</h2>

      {showInput && (
        <div>
          <label htmlFor="practice-reference">Merchant Reference</label>
          <input id="practice-reference" type="text" ref={inputRef} />

          <label htmlFor="class-name">Class name</label>
          <input id="class-name" type="text" ref={classInputRef} />
        </div>
      )}
      <button type="button" onClick={() => setShowInput((current) => !current)}>
        {showInput ? "Hide input" : "Show input "}
      </button>
      <button
        type="button"
        onClick={() => {
          focusCountRef.current += 1;
          console.log("Focus attempts:", focusCountRef.current);
          console.log("Input element:", inputRef.current);
          inputRef.current?.focus();
        }}
      >
        Focus input
      </button>
    </div>
  );
}
