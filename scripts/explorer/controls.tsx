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

function root(id: string) {
  const element = document.getElementById(id);
  return element ? createRoot(element) : null;
}

const sidebar = root("filters");
const scenarios = root("scenarios");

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
  sidebar?.render(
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
  scenarios?.render(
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

type BenchField = "group" | "basis" | "model" | "filter" | "search";
type BenchValues = Record<BenchField, string>;

export function benchmark(
  groups: Record<string, string>,
  models: Record<string, string>,
  onChange: (field: BenchField, value: string) => void,
) {
  const overview = root("score-controls")!;
  const replies = root("answer-controls")!;
  const options = (entries: Record<string, string>) =>
    Object.entries(entries).map(([value, label]) => ({ value, label }));
  const categories = options({ all: "All question types", ...groups });
  const bases = options({
    shared: "Shared by all models",
    individual: "All paired per model",
  });
  const names = options(models);
  const filters = options({
    all: "All replies",
    help: "Tools corrected a miss",
    hurt: "Tools lost a correct answer",
    checked: "Draft checked",
    unchecked: "No completed draft check",
    better: "Corrected after replay",
    worse: "Worse after replay",
    missing: "Unavailable response",
    error: "Invalid model output",
  });
  return (state: BenchValues, hasDrafts: boolean, hasChecks: boolean) => {
    function field(
      id: Exclude<BenchField, "search">,
      label: string,
      choices: Choice[],
    ) {
      return (
        <div className="bench-field">
          <label htmlFor={id}>{label}</label>
          <Picker
            id={id}
            label={label}
            options={choices}
            value={state[id]}
            onSelect={(value) => onChange(id, value)}
          />
        </div>
      );
    }
    overview.render(
      <>
        {field("group", "Question type", categories)}
        {field("basis", "Scoring set", bases)}
      </>,
    );
    replies.render(
      <>
        {field("model", "Model", names)}
        {field(
          "filter",
          "Show",
          filters.filter(
            ({ value }) =>
              (!["better", "worse"].includes(value) || hasDrafts) &&
              (!["checked", "unchecked"].includes(value) || hasChecks),
          ),
        )}
        <div className="bench-field">
          <label htmlFor="search">Question or ID</label>
          <div className="relative min-w-0">
            <Search
              className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground"
              aria-hidden="true"
            />
            <Input
              type="search"
              id="search"
              aria-controls="items"
              placeholder="Try HbA1c or L178"
              className="pl-9"
              value={state.search}
              onChange={(e) => onChange("search", e.target.value)}
            />
          </div>
        </div>
      </>,
    );
  };
}

// A local report can supply its own dimensions without changing the published study.
export function paired(
  onChange: (field: string, value: string) => void,
) {
  const panel = root("paired-controls")!;
  return (
    fields: { id: string; label: string; options: Choice[] }[],
    values: Record<string, string>,
  ) => {
    panel.render(
      <>
        {fields.map(({ id, label, options }) => (
          <div key={id} className="bench-field">
            <label htmlFor={id}>{label}</label>
            <Picker
              id={id}
              label={label}
              options={options}
              value={values[id]}
              onSelect={(value) => onChange(id, value)}
            />
          </div>
        ))}
        <div className="bench-field">
          <label htmlFor="query">Method, question or ID</label>
          <Input
            type="search"
            id="query"
            aria-controls="items"
            placeholder="Try sleep or M125"
            value={values.query}
            onChange={(e) => onChange("query", e.target.value)}
          />
        </div>
      </>,
    );
  };
}
