import { useState } from "react";

function PostCard({ post, index, updatePost }) {

  const [comment, setComment] = useState("");
  const [loadingLike, setLoadingLike] = useState(false);
  const [loadingComment, setLoadingComment] = useState(false);

  async function likePost() {

    setLoadingLike(true);

    await fetch("http://127.0.0.1:8000/like-post", {

      method: "POST",

      headers: {
        "Content-Type": "application/json"
      },

      body: JSON.stringify({
        post_url: post.url
      })

    });

    updatePost(index, { ...post, liked: true });

    setLoadingLike(false);

  }

  async function commentPost() {

    if (!comment) return;

    setLoadingComment(true);

    await fetch("http://127.0.0.1:8000/comment-post", {

      method: "POST",

      headers: {
        "Content-Type": "application/json"
      },

      body: JSON.stringify({
        post_url: post.url,
        comment: comment
      })

    });

    setComment("");

    setLoadingComment(false);

  }

  return (

    <div className="post-card">

      {/* Header */}
      <div className="post-header">

        <div className="avatar">
          {post.username[0].toUpperCase()}
        </div>

        <div>

          <div className="username">
            {post.username}
          </div>

          <div className="timestamp">
            LinkedIn Activity
          </div>

        </div>

      </div>


      {/* Content */}
      <div className="post-content">

        {post.text}

      </div>


      {/* Actions */}
      <div className="post-actions">

        <button
          className={`action-btn ${post.liked ? "liked" : ""}`}
          onClick={likePost}
          disabled={loadingLike}
        >
          👍 {post.liked ? "Liked" : "Like"}
        </button>

        <button className="action-btn">
          💬 Comment
        </button>

      </div>


      {/* Comment Box */}
      <div className="comment-box">

        <input
          type="text"
          placeholder="Write a comment..."
          value={comment}
          onChange={(e) => setComment(e.target.value)}
        />

        <button
          onClick={commentPost}
          disabled={loadingComment}
        >
          Post
        </button>

      </div>

    </div>

  );

}

export default PostCard;
