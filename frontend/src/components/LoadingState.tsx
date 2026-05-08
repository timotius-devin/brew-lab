interface LoadingStateProps {
  message: string;
}

export function LoadingState({ message }: LoadingStateProps) {
  return (
    <div className="loading-state">
      <div className="loader">
        <div className="loader-drop" />
        <div className="loader-cup" />
      </div>
      <p className="loading-text">{message}</p>
    </div>
  );
}
