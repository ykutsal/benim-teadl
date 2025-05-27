import { Link } from 'react-router';

export default (props) => {
  const button = (<button
    className={`btn btn-${props.kind} btn-${props.size}`}
    onClick={props.onClick}
    href={props.href}
    to={props.to}
    >
      {props.children}
    </button>)
  if (props.to)
    return <Link to={props.to}>{button}</Link>
  return button
}
