import { createRoot } from "react-dom/client";
import { Search } from "lucide-react";
import { Input } from "./ui/input";
import { Button } from "./ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "./ui/select";

type Choice = { label: string; value: string };
type PickerProps = {
  id: string;
  label: string;
  options: Choice[];
  value: string;
  onSelect: (value: string) => void;
};

function Picker({ id, label, options, value, onSelect }: PickerProps) {
  return (
    <Select value={value} onValueChange={onSelect}>
      <SelectTrigger id={id} aria-label={label} className="w-full min-w-0">
        <SelectValue />
      </SelectTrigger>
      <SelectContent position="popper" sideOffset={2} collisionPadding={12}>
        {options.map((option) => (
          <SelectItem key={option.value} value={option.value}>
            {option.label}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  );
}

const sidebar = createRoot(document.getElementById("filters")!);
const scenarios = createRoot(document.getElementById("scenarios")!);

type FilterProps = {
  query: string;
  category: string;
  categories: Choice[];
  count: string;
  compact: boolean;
  expanded: boolean;
  search: (value: string) => void;
  select: (value: string) => void;
  browse: (open: boolean) => void;
};

export function filters(props: FilterProps) {
  sidebar.render(
    <>
      <label htmlFor="query">
        Calculators{" "}
        <span id="count" aria-live="polite">
          {props.count}
        </span>
      </label>
      <div className="relative min-w-0">
        <Search
          className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground"
          aria-hidden="true"
        />
        <Input
          type="search"
          id="query"
          aria-controls="index"
          placeholder="Search methods"
          className="pl-9"
          value={props.query}
          onChange={(e) => props.search(e.target.value)}
          onKeyDown={(e) => {
            if (e.nativeEvent.isComposing) return;
            if (e.key === "Enter")
              document.querySelector<HTMLAnchorElement>("#index a")?.click();
            if (e.key === "Escape") {
              e.preventDefault();
              props.browse(false);
            }
          }}
        />
      </div>
      <Picker
        id="category"
        label="Calculation category"
        options={props.categories}
        value={props.category}
        onSelect={props.select}
      />
      {props.compact && (
        <Button
          type="button"
          id="browse"
          variant="outline"
          aria-controls="index"
          aria-expanded={props.expanded}
          onClick={() => props.browse(!props.expanded)}
        >
          {props.expanded ? "Hide calculator list" : "Show calculator list"}
          <span aria-hidden="true">{props.expanded ? "−" : "+"}</span>
        </Button>
      )}
    </>,
  );
}

export function scenario(
  method: string,
  labels: string[],
  selected: number,
  change: (index: number) => void,
) {
  scenarios.render(
    labels.length < 2 ? null : (
      <Picker
        key={method}
        id="scenario"
        label="Example input"
        value={String(selected)}
        options={labels.map((label, index) => ({
          label,
          value: String(index),
        }))}
        onSelect={(value) => change(Number(value))}
      />
    ),
  );
}
