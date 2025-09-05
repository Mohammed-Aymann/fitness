import { render, screen } from "@testing-library/react";
import App from "../src/app";

test("renders homepage", () => {
  render(<App />);
  const linkElement = screen.getByText(/home/i);
  expect(linkElement).toBeInTheDocument();
});
